import { LineChart } from "lucide-react";
import Link from "next/link";

export default function AuthLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen flex items-center justify-center bg-background">
      <div className="w-full max-w-md space-y-8 px-6">
        <div className="text-center">
          <Link href="/" className="inline-flex items-center gap-2">
            <LineChart className="h-10 w-10 text-primary" />
            <span className="text-2xl font-bold">Vendas1</span>
          </Link>
        </div>
        {children}
      </div>
    </div>
  );
}
