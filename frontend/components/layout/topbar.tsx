"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import {
  Bell,
  LogOut,
  Menu,
  Search,
  User,
} from "lucide-react";
import { useAuth } from "@/hooks/use-auth";
import { useNotifications, useMarkAllNotificationsRead } from "@/hooks/use-notifications";
import { useSearch } from "@/hooks/use-search";
import { ThemeToggle } from "@/components/shared/theme-toggle";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Avatar, AvatarFallback, AvatarImage } from "@/components/ui/avatar";
import { getInitials } from "@/lib/utils";
import { MobileNav } from "./mobile-nav";

export function Topbar() {
  const router = useRouter();
  const { user, logout } = useAuth();
  const [searchQuery, setSearchQuery] = useState("");
  const [searchOpen, setSearchOpen] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  const { data: notifications } = useNotifications({ unread_only: true, page: 1 });
  const markAllRead = useMarkAllNotificationsRead();
  const { data: searchResults } = useSearch(searchQuery, ["job", "company"]);

  const unreadCount = notifications?.items?.filter((n) => !n.is_read).length ?? 0;

  const handleLogout = async () => {
    await logout();
    router.push("/login");
  };

  return (
    <>
      <header className="sticky top-0 z-40 flex h-16 items-center gap-3 border-b border-border/60 bg-background/80 px-4 backdrop-blur-md lg:px-6">
        <Button
          variant="ghost"
          size="icon"
          className="lg:hidden"
          onClick={() => setMobileOpen(true)}
          aria-label="Open menu"
        >
          <Menu className="h-5 w-5" />
        </Button>

        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-muted-foreground" />
          <Input
            placeholder="Search jobs, companies…"
            className="pl-9"
            value={searchQuery}
            onChange={(e) => {
              setSearchQuery(e.target.value);
              setSearchOpen(e.target.value.length >= 2);
            }}
            onFocus={() => searchQuery.length >= 2 && setSearchOpen(true)}
            onBlur={() => setTimeout(() => setSearchOpen(false), 200)}
            onKeyDown={(e) => {
              if (e.key === "Enter" && searchQuery.trim()) {
                router.push(`/search?q=${encodeURIComponent(searchQuery.trim())}`);
                setSearchOpen(false);
              }
            }}
          />
          {searchOpen && searchResults?.results?.length ? (
            <div className="absolute left-0 right-0 top-full z-50 mt-1 max-h-80 overflow-y-auto rounded-lg border border-border bg-popover shadow-lg">
              {searchResults.results.slice(0, 8).map((result) => (
                <button
                  key={`${result.type}-${result.id}`}
                  type="button"
                  className="flex w-full flex-col gap-0.5 border-b border-border/50 px-4 py-3 text-left last:border-0 hover:bg-accent"
                  onMouseDown={() => {
                    router.push(result.link);
                    setSearchOpen(false);
                    setSearchQuery("");
                  }}
                >
                  <span className="text-sm font-medium">{result.title}</span>
                  {result.subtitle ? (
                    <span className="text-xs text-muted-foreground">{result.subtitle}</span>
                  ) : null}
                </button>
              ))}
            </div>
          ) : null}
        </div>

        <div className="flex items-center gap-1">
          <ThemeToggle />

          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button variant="ghost" size="icon" className="relative h-9 w-9">
                <Bell className="h-4 w-4" />
                {unreadCount > 0 ? (
                  <span className="absolute -right-0.5 -top-0.5 flex h-4 min-w-4 items-center justify-center rounded-full bg-teal-500 px-1 text-[10px] font-bold text-ink-950">
                    {unreadCount > 9 ? "9+" : unreadCount}
                  </span>
                ) : null}
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end" className="w-80">
              <DropdownMenuLabel className="flex items-center justify-between">
                Notifications
                {unreadCount > 0 ? (
                  <button
                    type="button"
                    className="text-xs font-normal text-teal-400 hover:underline"
                    onClick={() => markAllRead.mutate()}
                  >
                    Mark all read
                  </button>
                ) : null}
              </DropdownMenuLabel>
              <DropdownMenuSeparator />
              {notifications?.items?.length ? (
                notifications.items.slice(0, 6).map((n) => (
                  <DropdownMenuItem key={n.id} asChild>
                    <Link href={n.link || "#"} className="flex flex-col items-start gap-0.5">
                      <span className="font-medium">{n.title}</span>
                      <span className="text-xs text-muted-foreground line-clamp-2">{n.body}</span>
                    </Link>
                  </DropdownMenuItem>
                ))
              ) : (
                <div className="px-2 py-6 text-center text-sm text-muted-foreground">
                  No notifications
                </div>
              )}
            </DropdownMenuContent>
          </DropdownMenu>

          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button variant="ghost" className="h-9 gap-2 px-2">
                <Avatar className="h-7 w-7">
                  <AvatarImage src={user?.avatar_url || undefined} />
                  <AvatarFallback className="bg-teal-500/20 text-xs text-teal-300">
                    {getInitials(user?.full_name, user?.email)}
                  </AvatarFallback>
                </Avatar>
                <span className="hidden text-sm md:inline">
                  {user?.full_name || user?.email?.split("@")[0]}
                </span>
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent align="end">
              <DropdownMenuLabel>My account</DropdownMenuLabel>
              <DropdownMenuSeparator />
              <DropdownMenuItem asChild>
                <Link href="/profile">
                  <User className="mr-2 h-4 w-4" />
                  Profile
                </Link>
              </DropdownMenuItem>
              <DropdownMenuItem asChild>
                <Link href="/settings">
                  Settings
                </Link>
              </DropdownMenuItem>
              <DropdownMenuSeparator />
              <DropdownMenuItem onClick={handleLogout}>
                <LogOut className="mr-2 h-4 w-4" />
                Log out
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        </div>
      </header>

      <MobileNav open={mobileOpen} onOpenChange={setMobileOpen} />
    </>
  );
}
