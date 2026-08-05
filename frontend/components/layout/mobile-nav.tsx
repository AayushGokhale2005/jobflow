"use client";

import { Sidebar } from "./sidebar";
import {
  Dialog,
  DialogContent,
  DialogTitle,
} from "@/components/ui/dialog";

export function MobileNav({
  open,
  onOpenChange,
}: {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}) {
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="h-full max-w-xs rounded-none border-r p-0 sm:max-w-xs">
        <DialogTitle className="sr-only">Navigation</DialogTitle>
        <Sidebar onNavigate={() => onOpenChange(false)} />
      </DialogContent>
    </Dialog>
  );
}
