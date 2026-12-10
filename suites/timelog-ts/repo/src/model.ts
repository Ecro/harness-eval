/** The entry record. */
export interface Entry {
  id: string;
  on: string; // date, "YYYY-MM-DD"
  minutes: number; // time spent, whole minutes
  project: string;
  note: string;
}
