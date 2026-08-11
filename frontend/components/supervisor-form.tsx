"use client";

import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Button } from "@/components/ui/button";
import { Input, Textarea, Select, Label } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { AVAILABLE_TOOLS, type Supervisor, type WakePolicy } from "@/types";

const schema = z.object({
  name: z.string().min(1),
  description: z.string().optional(),
  base_prompt: z.string().min(1),
  default_wake_policy: z.enum(["aggressive", "balanced", "conservative"]),
  llm_model: z.string().min(1),
  temperature: z.number().min(0).max(2),
  aggressiveness: z.number().min(1).max(10),
});

type FormData = z.infer<typeof schema>;

interface SupervisorFormProps {
  initial?: Partial<Supervisor>;
  onSubmit: (data: FormData & { available_tools: string[] }) => Promise<void>;
  submitLabel?: string;
}

export function SupervisorForm({ initial, onSubmit, submitLabel = "Create Supervisor" }: SupervisorFormProps) {
  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<FormData>({
    resolver: zodResolver(schema),
    defaultValues: {
      name: initial?.name || "",
      description: initial?.description || "",
      base_prompt: initial?.base_prompt || "",
      default_wake_policy: (initial?.default_wake_policy as WakePolicy) || "balanced",
      llm_model: initial?.llm_model || "llama-3.3-70b-versatile",
      temperature: initial?.temperature ?? 0.3,
      aggressiveness: initial?.aggressiveness ?? 5,
    },
  });

  return (
    <Card>
      <CardHeader>
        <CardTitle>{submitLabel}</CardTitle>
      </CardHeader>
      <CardContent>
        <form
          onSubmit={handleSubmit((data) => onSubmit({ ...data, available_tools: AVAILABLE_TOOLS }))}
          className="space-y-4"
        >
          <div>
            <Label>Name</Label>
            <Input {...register("name")} />
            {errors.name && <p className="text-xs text-red-500">{errors.name.message}</p>}
          </div>
          <div>
            <Label>Description</Label>
            <Input {...register("description")} />
          </div>
          <div>
            <Label>Base Prompt</Label>
            <Textarea {...register("base_prompt")} rows={4} />
            {errors.base_prompt && <p className="text-xs text-red-500">{errors.base_prompt.message}</p>}
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <Label>Wake Policy</Label>
              <Select {...register("default_wake_policy")}>
                <option value="aggressive">Aggressive</option>
                <option value="balanced">Balanced</option>
                <option value="conservative">Conservative</option>
              </Select>
            </div>
            <div>
              <Label>LLM Model</Label>
              <Input {...register("llm_model")} />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-4">
            <div>
              <Label>Temperature</Label>
              <Input type="number" step="0.1" {...register("temperature", { valueAsNumber: true })} />
            </div>
            <div>
              <Label>Aggressiveness (1-10)</Label>
              <Input type="number" {...register("aggressiveness", { valueAsNumber: true })} />
            </div>
          </div>
          <Button type="submit" disabled={isSubmitting}>
            {isSubmitting ? "Saving..." : submitLabel}
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}
