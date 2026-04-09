import { LayoutAnalysisTask } from "@heartstamp/shared";
import { Loader2, CheckCircle2, XCircle, ChevronDown, ChevronUp } from "lucide-react";
import { cn } from "../lib/utils";

interface TaskRowProps {
  task: LayoutAnalysisTask;
  isExpanded: boolean;
  onToggleExpand: () => void;
}

export function AnalysisTaskRow({ task, isExpanded, onToggleExpand }: TaskRowProps) {
  return (
    <div className="group">
      <div 
        onClick={onToggleExpand}
        className="p-5 flex items-center justify-between cursor-pointer hover:bg-slate-50 transition-colors"
        role="button"
        aria-expanded={isExpanded}
      >
        <div className="flex items-center space-x-4">
          <StatusIcon status={task.status} />
          <div>
            <p className="text-sm font-semibold text-slate-800 truncate max-w-xs">{task.filename}</p>
            <p className="text-xs text-slate-400 mt-1 font-mono">Trace ID: {task.id.split("-")[0]}</p>
          </div>
        </div>
        <div className="flex items-center space-x-4">
          <StatusBadge status={task.status} />
          {isExpanded ? (
            <ChevronUp className="w-5 h-5 text-slate-400" aria-hidden="true" />
          ) : (
            <ChevronDown className="w-5 h-5 text-slate-400" aria-hidden="true" />
          )}
        </div>
      </div>

      {isExpanded && <TaskDetails task={task} />}
    </div>
  );
}

function StatusIcon({ status }: { status: LayoutAnalysisTask["status"] }) {
  switch (status) {
    case "PENDING":
    case "ANALYZING":
      return <Loader2 className="w-5 h-5 text-indigo-500 animate-spin" />;
    case "COMPLETED":
      return <CheckCircle2 className="w-5 h-5 text-emerald-500" />;
    case "FAILED":
      return <XCircle className="w-5 h-5 text-red-500" />;
  }
}

function StatusBadge({ status }: { status: LayoutAnalysisTask["status"] }) {
  const badgeConfig = {
    PENDING: "bg-slate-100 text-slate-600",
    ANALYZING: "bg-indigo-100 text-indigo-700",
    COMPLETED: "bg-emerald-100 text-emerald-700",
    FAILED: "bg-red-100 text-red-700",
  } as const;

  const labels = {
    PENDING: "QUEUED",
    ANALYZING: "ANALYZING",
    COMPLETED: "FINALIZED",
    FAILED: "FAILED",
  } as const;

  return (
    <span className={cn("px-2 py-1 rounded-full text-xs font-bold tracking-wider", badgeConfig[status])}>
      {labels[status]}
    </span>
  );
}

function TaskDetails({ task }: { task: LayoutAnalysisTask }) {
  return (
    <div className="p-5 bg-slate-50 border-t border-slate-100">
      <div className="flex items-center justify-between mb-3">
        <h4 className="text-xs font-bold text-slate-500 uppercase tracking-widest">Layout Analysis Payload</h4>
      </div>
      
      {(task.status === "ANALYZING" || task.status === "PENDING") ? (
        <div className="text-sm text-slate-500 italic py-4">Engine is currently analyzing the artifact...</div>
      ) : task.error ? (
        <div className="bg-red-50 text-red-700 p-4 rounded text-sm font-mono whitespace-pre-wrap">
          Engine Failure: {task.error}
        </div>
      ) : (
        <div className="bg-slate-900 rounded-lg p-4 overflow-x-auto shadow-inner">
          <pre className="text-xs font-mono text-emerald-400 leading-relaxed">
            {JSON.stringify(task.result, null, 2)}
          </pre>
        </div>
      )}
    </div>
  );
}