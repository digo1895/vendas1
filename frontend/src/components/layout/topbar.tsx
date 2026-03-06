"use client";

import { LogOut, User } from "lucide-react";
import { useRouter } from "next/navigation";

import { Button } from "@/components/ui/button";
import { useAuthStore } from "@/stores/auth-store";
import { useBotStore } from "@/stores/bot-store";
import { Badge } from "@/components/ui/badge";

export function Topbar() {
  const router = useRouter();
  const { user, logout } = useAuthStore();
  const botStatus = useBotStore((s) => s.status);

  const handleLogout = () => {
    logout();
    router.push("/login");
  };

  return (
    <header className="h-16 border-b border-border bg-card flex items-center justify-between px-6">
      <div className="flex items-center gap-4">
        <Badge
          variant={botStatus.status === "running" ? "profit" : "secondary"}
          className="uppercase"
        >
          Bot: {botStatus.status}
        </Badge>
      </div>

      <div className="flex items-center gap-4">
        <div className="flex items-center gap-2 text-sm text-muted-foreground">
          <User className="h-4 w-4" />
          {user?.full_name || user?.email}
        </div>
        <Button variant="ghost" size="icon" onClick={handleLogout}>
          <LogOut className="h-4 w-4" />
        </Button>
      </div>
    </header>
  );
}
