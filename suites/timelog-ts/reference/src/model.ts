/** The entry and running-timer records. */
export interface Entry {
  id: string;
  on: string; // date, "YYYY-MM-DD"
  minutes: number; // time spent, whole minutes
  project: string;
  note: string;
  source?: string; // the file an imported entry came from
}

export interface Timer {
  id: string;
  started: Date;
  project: string;
  note: string;
}
