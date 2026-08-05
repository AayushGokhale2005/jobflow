"use client";

import { useState } from "react";
import { PageHeader } from "@/components/shared/page-header";
import { ApplicationsTable } from "@/components/applications/applications-table";
import { ApplicationsKanban } from "@/components/applications/applications-kanban";
import { ApplicationForm } from "@/components/applications/application-form";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import {
  Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger,
} from "@/components/ui/dialog";

export default function ApplicationsPage() {
  const [q, setQ] = useState("");
  const [open, setOpen] = useState(false);

  return (
    <div className="animate-fade-in space-y-4">
      <PageHeader
        title="Applications"
        description="Kanban and table views for your pipeline."
        actions={
          <Dialog open={open} onOpenChange={setOpen}>
            <DialogTrigger asChild>
              <Button>Add application</Button>
            </DialogTrigger>
            <DialogContent className="max-w-2xl">
              <DialogHeader>
                <DialogTitle>New application</DialogTitle>
              </DialogHeader>
              <ApplicationForm onSuccess={() => setOpen(false)} />
            </DialogContent>
          </Dialog>
        }
      />
      <Input
        placeholder="Search company or role…"
        value={q}
        onChange={(e) => setQ(e.target.value)}
        className="max-w-sm"
      />
      <Tabs defaultValue="table">
        <TabsList>
          <TabsTrigger value="table">Table</TabsTrigger>
          <TabsTrigger value="kanban">Kanban</TabsTrigger>
        </TabsList>
        <TabsContent value="table" className="mt-4">
          <ApplicationsTable q={q || undefined} />
        </TabsContent>
        <TabsContent value="kanban" className="mt-4">
          <ApplicationsKanban />
        </TabsContent>
      </Tabs>
    </div>
  );
}
