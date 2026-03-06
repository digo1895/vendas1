"use client";

import { LogOut, Menu, User } from "lucide-react";
import { useRouter } from "next/navigation";

import { Button } from "@/components/ui/button";
import { useAuthStore } from "@/stores/auth-store";
import { useBotStore } from "@/stores/bot-store";
import { Badge } from "@/components/ui/badge";

interface TopbarProps {
  onMenuToggle?: () => void;
}

export function Topbar({ onMenuToggle }: TopbarProps) {
  const router = useRouter();
  const { user, logout } = useAuthStore();
  const botStatus = useBotStore((s) => s.status);

  const handleLogout = () => {
    logout();
    router.push("/login");
  };

  return (
    <header className="h-14 lg:h-16 border-b border-border bg-card flex items-center justify-between px-3 lg:px-6">
      <div className="flex items-center gap-2 lg:gap-4">
        <button
          onClick={onMenuToggle}
          className="lg:hidden h-10 w-10 flex items-center justify-center rounded-md hover:bg-accent transition-colors"
        >
          <Menu className="h-5 w-5" />
        </button>

        <Badge
          variant={botStatus.status === "running" ? "profit" : "secondary"}
          className="uppercase text-[10px] lg:text-xs"
        >
          Bot: {botStatus.status}
        </Badge>
      </div>

      <div className="flex items-center gap-2 lg:gap-4">
        <div className="hidden sm:flex items-center gap-2 text-sm text-muted-foreground">
          <User className="h-4 w-4" />
          <span className="max-w-[120px] truncate">{user?.full_name || user?.email}</span>
        </div>
        <Button variant="ghost" size="icon" onClick={handleLogout} className="h-10 w-10">
          <LogOut className="h-4 w-4" />
        </Button>
      </div>
    </header>
  );
}
