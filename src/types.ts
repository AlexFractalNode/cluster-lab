// Request and response shapes of src/py/engine.py (op-based, stateless).

export type View = 'preprocess' | 'semi' | 'unsupervised'
export type Stage = 'random' | 'representatives' | 'full' | 'partial'

export type EngineRequest =
  | { op: 'preprocess', k: number }
  | { op: 'semi', stage: Stage, pct: number }
  | { op: 'unsupervised', k: number }

export interface PreprocessResult {
  ok: true
  op: 'preprocess'
  k: number
  baseline_accuracy: number
  pipeline_accuracy: number
  error_reduction: number
  example: { image: number[], label: number, distances: number[] }
  code: string
  elapsed_ms: number
}

export interface SemiResult {
  ok: true
  op: 'semi'
  stage: Stage
  pct: number
  accuracy: number
  n_labeled: number
  n_human_labels: number
  propagated_label_accuracy: number | null
  representatives: number[][]
  representative_labels: number[]
  code: string
  elapsed_ms: number
}

export interface UnsupervisedResult {
  ok: true
  op: 'unsupervised'
  k: number
  centers: number[][]
  cluster_digit: number[]
  accuracy: number
  confusion: number[][]
  code: string
  elapsed_ms: number
}

export interface EngineFailure {
  ok: false
  code: string
  message: string
}

export type EngineResult = PreprocessResult | SemiResult | UnsupervisedResult
export type EngineResponse = EngineResult | EngineFailure

export interface GridSearch {
  k: number[]
  mean_cv_accuracy: number[]
  best_k: number
  test_accuracy_best: number
  sklearn_version: string
  scipy_version?: string
  generated: string
  /** Same grid search run in Pyodide (the browser runtime), see docs/ZAHLEN.md */
  pyodide_check?: { scipy_version: string, best_k: number, tied_best_k: number[], best_mean_cv_accuracy: number, test_accuracy_best: number, generated: string }
}
