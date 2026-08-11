"use client";

import { useAppStore } from "@/store/useAppStore";
import { X } from "lucide-react";
import { useEffect } from "react";

export function Toast() {
  const { toast, clearToast } = useAppStore();

  useEffect(() => {
    if (toast) {
      const timer = setTimeout(clearToast, 4000);
      return () => clearTimeout(timer);
    }
  }, [toast, clearToast]);

  if (!toast) return null;

  const colors = {
    success: "bg-green-600",
    error: "bg-red-600",
    info: "bg-blue-600",
  };

  return (
    <div className={`fixed bottom-4 right-4 z-50 flex items-center gap-2 rounded-lg ${colors[toast.type]} px-4 py-3 text-white shadow-lg`}>
      <span className="text-sm">{toast.message}</span>
      <button onClick={clearToast}><X className="h-4 w-4" /></button>
    </div>
  );
}
