"""Full-text search repository."""

from typing import Any
from uuid import UUID

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession


class SearchRepository:
  """PostgreSQL full-text search across indexed entities."""

  ENTITY_TABLES = {
      "job": ("jobs", "title", "description"),
      "application": ("applications", "company_name", "role", "notes"),
      "resume": ("resumes", "title", "raw_text"),
      "cover_letter": ("cover_letters", "company", "role", "markdown_content"),
      "email": ("emails", "subject", "body_text"),
      "company": ("companies", "name", "description"),
  }

  def __init__(self, session: AsyncSession) -> None:
      self.session = session

  async def search(
      self,
      query: str,
      entity_types: list[str],
      user_id: UUID | None = None,
      limit: int = 20,
  ) -> list[dict[str, Any]]:
      results: list[dict[str, Any]] = []
      ts_query = query.replace("'", "''")

      for entity_type in entity_types:
          if entity_type not in self.ENTITY_TABLES:
              continue
          table, *text_cols = self.ENTITY_TABLES[entity_type]
          user_filter = ""
          params: dict[str, Any] = {"query": ts_query, "limit": limit}

          if entity_type in ("application", "resume", "cover_letter", "email") and user_id:
              user_filter = "AND user_id = :user_id"
              params["user_id"] = str(user_id)

          sql = text(f"""
              SELECT id, '{entity_type}' as entity_type,
                     ts_rank(search_vector, plainto_tsquery('english', :query)) as score,
                     {text_cols[0]} as title
              FROM {table}
              WHERE search_vector @@ plainto_tsquery('english', :query)
              {user_filter}
              ORDER BY score DESC
              LIMIT :limit
          """)
          try:
              rows = await self.session.execute(sql, params)
              for row in rows:
                  results.append({
                      "entity_type": entity_type,
                      "entity_id": row.id,
                      "title": row.title or "",
                      "score": float(row.score or 0),
                  })
          except Exception:
              # Fallback ILIKE search when tsvector not populated
              pattern = f"%{query}%"
              ilike_conditions = " OR ".join(f"{col} ILIKE :pattern" for col in text_cols)
              fallback_sql = text(f"""
                  SELECT id, '{entity_type}' as entity_type, 0.5 as score, {text_cols[0]} as title
                  FROM {table}
                  WHERE ({ilike_conditions})
                  {user_filter}
                  LIMIT :limit
              """)
              params["pattern"] = pattern
              rows = await self.session.execute(fallback_sql, params)
              for row in rows:
                  results.append({
                      "entity_type": entity_type,
                      "entity_id": row.id,
                      "title": row.title or "",
                      "score": 0.5,
                  })

      results.sort(key=lambda x: x["score"], reverse=True)
      return results[:limit]
