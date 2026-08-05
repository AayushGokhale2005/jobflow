"use client";

import { Download } from "lucide-react";
import type { CoverLetter } from "@/lib/types";
import { api } from "@/lib/api";
import { downloadBlob } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { toast } from "sonner";
import { getErrorMessage } from "@/lib/api";

export function CoverLetterPreview({ letter }: { letter: CoverLetter }) {
  const html = letter.html_content || letter.markdown_content.replace(/\n/g, "<br/>");

  const download = async () => {
    try {
      const blob = await api.coverLetters.downloadPdf(letter.id);
      downloadBlob(blob, `cover-letter-${letter.company}.pdf`);
    } catch (e) {
      toast.error(getErrorMessage(e));
    }
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="font-serif text-xl">{letter.role}</h3>
          <p className="text-sm text-muted-foreground">{letter.company}</p>
        </div>
        <Button onClick={download} variant="outline" className="gap-2">
          <Download className="h-4 w-4" /> Download PDF
        </Button>
      </div>
      <div
        className="markdown-preview rounded-xl border border-border/60 bg-card/50 p-6"
        dangerouslySetInnerHTML={{ __html: html }}
      />
    </div>
  );
}
