"use client";

import { useState } from "react";
import useSWR from "swr";
import { UploadCloud, FileText, Loader2 } from "lucide-react";
import { LayoutAnalysisTask } from "@heartstamp/shared";
import { AnalysisTaskRow } from "../components/AnalysisTaskRow";

const getApiUrl = () => {
  if (typeof window !== "undefined") {
    return process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
  }
  return process.env.INTERNAL_API_URL || process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
};

const fetchTasks = async (): Promise<LayoutAnalysisTask[]> => {
  const response = await fetch(`${getApiUrl()}/api/v1/tasks`);
  if (!response.ok) throw new Error("Failed to synchronize pipeline tasks");
  return response.json();
};

export default function Home() {
  const [activeUpload, setActiveUpload] = useState<File | null>(null);
  const [isTransmitting, setIsTransmitting] = useState(false);
  const [expandedTaskId, setExpandedTaskId] = useState<string | null>(null);
  const [submissionError, setSubmissionError] = useState<string>("");

  const { data: analysisTasks = [], mutate: mutateTasks } = useSWR<LayoutAnalysisTask[]>(
    "/tasks",
    fetchTasks,
    { refreshInterval: 3000, fallbackData: [] }
  );

  const handleArtifactSelection = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (file) {
      setActiveUpload(file);
      setSubmissionError("");
    }
  };

  const handleArtifactSubmission = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!activeUpload) return;

    setIsTransmitting(true);
    setSubmissionError("");

    try {
      const payload = new FormData();
      payload.append("artifact", activeUpload);

      const response = await fetch(`${getApiUrl()}/api/v1/tasks`, {
        method: "POST",
        body: payload,
      });

      if (!response.ok) {
        const errorDetails = await response.json().catch(() => ({ detail: "Unknown server error" }));
        throw new Error(errorDetails.detail || `Server rejected payload with status ${response.status}`);
      }

      await mutateTasks();
      
      setActiveUpload(null);
      const fileInput = document.getElementById("artifact-upload") as HTMLInputElement;
      if (fileInput) fileInput.value = "";
      
    } catch (submissionFailure: any) {
      console.error("Artifact submission rejected", {
        filename: activeUpload.name,
        error: submissionFailure
      });
      setSubmissionError(submissionFailure.message || "Failed to submit artifact for processing.");
    } finally {
      setIsTransmitting(false);
    }
  };

  return (
    <main className="max-w-4xl mx-auto py-16 px-6">
      <div className="mb-10 text-center">
        <div className="flex justify-center mb-4">
          <div className="bg-indigo-100 p-3 rounded-full">
            <UploadCloud className="w-8 h-8 text-indigo-600" />
          </div>
        </div>
        <h1 className="text-4xl font-extrabold tracking-tight text-slate-900">Visual Pipeline Console</h1>
        <p className="text-slate-500 mt-3 text-lg">Ingest physical assets for layout analysis and extraction.</p>
      </div>

      <div className="bg-white shadow-xl shadow-slate-200/50 ring-1 ring-slate-200 rounded-2xl p-8 mb-8">
        <form onSubmit={handleArtifactSubmission} className="flex flex-col items-center">
          <div className="w-full mb-6">
            <label 
              htmlFor="artifact-upload" 
              className="flex flex-col items-center justify-center w-full h-40 border-2 border-slate-300 border-dashed rounded-xl cursor-pointer bg-slate-50 hover:bg-slate-100 transition-colors focus-within:ring-2 focus-within:ring-indigo-500 focus-within:ring-offset-2"
            >
              <div className="flex flex-col items-center justify-center pt-5 pb-6">
                <FileText className="w-8 h-8 text-slate-400 mb-3" />
                <p className="mb-2 text-sm text-slate-500">
                  <span className="font-semibold">Select physical asset</span> or drag and drop
                </p>
                <p className="text-xs text-slate-500">Supported formats: JPEG, PNG, PDF</p>
              </div>
              <input 
                id="artifact-upload" 
                type="file" 
                className="sr-only" 
                accept="image/jpeg,image/png,application/pdf"
                onChange={handleArtifactSelection}
              />
            </label>
          </div>

          {activeUpload && (
            <div className="w-full flex items-center justify-between bg-slate-50 p-4 rounded-lg border border-slate-200 mb-6">
              <div className="flex items-center space-x-3 truncate">
                <FileText className="w-5 h-5 text-indigo-500 flex-shrink-0" />
                <span className="text-sm font-medium text-slate-700 truncate">{activeUpload.name}</span>
              </div>
              <span className="text-xs text-slate-500 font-medium">{(activeUpload.size / 1024).toFixed(1)} KB</span>
            </div>
          )}

          <button 
            disabled={!activeUpload || isTransmitting} 
            type="submit" 
            className="w-full flex justify-center items-center py-3 px-4 border border-transparent rounded-lg shadow-sm text-sm font-bold text-white bg-indigo-600 hover:bg-indigo-700 focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-indigo-500 disabled:opacity-50 transition-all"
          >
            {isTransmitting ? <Loader2 className="w-5 h-5 mr-2 animate-spin" /> : <UploadCloud className="w-5 h-5 mr-2" />}
            {isTransmitting ? "Transmitting payload..." : "Queue Artifact"}
          </button>
        </form>

        {submissionError && (
          <div className="mt-6 bg-red-50 border-l-4 border-red-500 p-4 rounded-r-md shadow-sm" role="alert">
            <p className="text-sm font-medium text-red-800">{submissionError}</p>
          </div>
        )}
      </div>

      <div>
        <h2 className="text-xl font-bold text-slate-800 mb-4 px-1">Ingestion Queue</h2>
        <div className="bg-white shadow-sm ring-1 ring-slate-200 rounded-2xl overflow-hidden">
          {analysisTasks.length === 0 ? (
            <div className="p-8 text-center text-slate-500 text-sm">
              Queue is empty. Submit an artifact to initiate processing.
            </div>
          ) : (
            <div className="divide-y divide-slate-100">
              {analysisTasks.map((task) => (
                <AnalysisTaskRow 
                  key={task.id} 
                  task={task} 
                  isExpanded={expandedTaskId === task.id}
                  onToggleExpand={() => setExpandedTaskId(expandedTaskId === task.id ? null : task.id)}
                />
              ))}
            </div>
          )}
        </div>
      </div>
    </main>
  );
}