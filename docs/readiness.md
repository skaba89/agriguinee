# Readiness candidate
Checks both restricted database principals. Route registration is deferred to the next consolidated backend integration to avoid conflicts with weather API registration. Does not expose connection details. Liveness remains separate. Monitor only from private infrastructure; production deployment and actual database readiness test still required.
