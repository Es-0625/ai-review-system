// --require executes before the installed Node test parent starts file children.
// Node 24 loads this synchronous ESM module without changing test isolation.
require('./parent-preload.mjs');
