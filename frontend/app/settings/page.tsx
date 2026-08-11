import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export default function SettingsPage() {
  return (
    <div className="mx-auto max-w-2xl space-y-6">
      <h1 className="text-3xl font-bold">Settings</h1>
      <Card>
        <CardHeader><CardTitle>Environment</CardTitle></CardHeader>
        <CardContent className="space-y-2 text-sm">
          <p><span className="text-slate-500">API URL:</span> {process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}</p>
          <p className="text-slate-400">Configure environment variables in .env for API and LLM settings.</p>
        </CardContent>
      </Card>
      <Card>
        <CardHeader><CardTitle>Temporal UI</CardTitle></CardHeader>
        <CardContent className="text-sm">
          <p>Monitor workflows at <a href="http://localhost:8080" className="text-blue-600 hover:underline" target="_blank" rel="noreferrer">http://localhost:8080</a></p>
        </CardContent>
      </Card>
    </div>
  );
}
