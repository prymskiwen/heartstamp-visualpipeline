export type ProcessingStatus = "PENDING" | "ANALYZING" | "COMPLETED" | "FAILED";

export interface PrintPreflightMetadata {
  dpi_estimated: number | null;
  color_space: string | null;
  has_bleed_margins: boolean | null;
  is_print_ready: boolean | null;
}

export interface LayoutAnalysisTask {
  id: string;
  filename: string;
  status: ProcessingStatus;
  result: {
    preflight_checks?: PrintPreflightMetadata;
    extracted_content?: string | null;
    detected_regions?: Array<{ label: string; bbox?: number[]; content?: string }>;
  } | null;
  error: string | null;
  created_at: string;
}

export interface TaskSubmissionResponse {
  id: string;
  status: ProcessingStatus;
  message: string;
}