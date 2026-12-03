import type { Stage } from './types'

// Saved outputs of notebook 07 (scikit-learn 1.5.0). The lab shows them next to its own
// result only if the two differ (see docs/ZAHLEN.md).

export const NOTEBOOK = {
  baseline: 0.9688888888888889,
  pipeline50: 0.98,
  errorReduction50: 0.3571428571428561,
  bestK: 77,
  testBestK: 0.9866666666666667,
  semi: {
    random: 0.8333333333333334,
    representatives: 0.9133333333333333,
    full: 0.9288888888888889,
    partial: 0.9155555555555556,
  } satisfies Record<Stage, number>,
  propagated20: 0.9862542955326461,
  unsupervised10: 0.7440178074568725,
}

/** True if a lab value differs visibly (in the shown 0.1 % precision) from the notebook. */
export function differs(lab: number, notebook: number): boolean {
  return Math.abs(lab - notebook) >= 0.0005
}
