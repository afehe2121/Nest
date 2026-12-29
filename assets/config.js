/* Nest runtime configuration. Filled in at deploy time.
   The anon key is public by design: row level security keeps every row readable
   only by a signed-in user. */
window.NEST_CONFIG = {
  supabaseUrl: "",
  supabaseAnonKey: ""
};
