"""M/M/c queueing model (Erlang C).

Assumptions
-----------
* Arrivals are Poisson with rate lambda (patients per HOUR).
* Each server has exponential service time, rate mu (patients per HOUR per server).
* c identical servers (doctors, beds, counters) share one FIFO queue.
* Infinite queue and population. Steady state needs rho < 1.

Formulas (a = lambda / mu is the offered load)
----------------------------------------------
rho = lambda / (c * mu)
P0  = [ sum_{n=0}^{c-1} a^n / n!  +  a^c / (c! * (1 - rho)) ] ^ -1
Lq  = P0 * a^c * rho / (c! * (1 - rho)^2)
Wq  = Lq / lambda            (Little's law)
W   = Wq + 1 / mu
L   = lambda * W  = Lq + a
Pw  = a^c / (c! * (1 - rho)) * P0     (probability a patient must wait, Erlang C)

Times come out in HOURS because the rates are per hour. The result also
carries the same times in minutes.
"""
from config import MAX_SERVERS
from .validators import ValidationError, positive_integer, positive_number


def _terms_sum(a, c):
    """Return (sum_{n=0}^{c-1} a^n/n!, a^c/c!) using a running term, which avoids huge factorials."""
    term = 1.0           # a^0 / 0!
    total = 0.0
    for n in range(c):
        total += term
        term *= a / (n + 1)   # now a^(n+1) / (n+1)!
    return total, term        # term is a^c / c!


def mmc_metrics(arrival_rate, service_rate, servers):
    """Compute all M/M/c measures. Raises ValidationError for bad or unstable input."""
    lam = positive_number(arrival_rate, "Arrival rate (lambda)")
    mu = positive_number(service_rate, "Service rate (mu)")
    c = positive_integer(servers, "Number of servers (c)", maximum=MAX_SERVERS)

    rho = lam / (c * mu)
    if rho >= 1:
        minimum = int(lam // mu) + 1
        raise ValidationError(
            f"System is unstable: utilization rho = {rho:.4f} (must be less than 1). "
            f"Increase the servers (at least {minimum} needed) or the service rate, "
            f"or reduce the arrival rate."
        )

    a = lam / mu
    partial_sum, a_c_over_c_fact = _terms_sum(a, c)
    last_term = a_c_over_c_fact / (1 - rho)
    p0 = 1.0 / (partial_sum + last_term)
    p_wait = last_term * p0                      # Erlang C
    lq = p_wait * rho / (1 - rho)                # same as P0*a^c*rho/(c!(1-rho)^2)
    wq = lq / lam
    w = wq + 1.0 / mu
    l = lam * w

    return {
        "arrival_rate": lam,
        "service_rate": mu,
        "servers": c,
        "offered_load": a,
        "utilization": rho,
        "p0": p0,
        "prob_wait": p_wait,
        "L": l,
        "Lq": lq,
        "W_hours": w,
        "Wq_hours": wq,
        "W_minutes": w * 60,
        "Wq_minutes": wq * 60,
        "stable": True,
    }


def compare_servers(arrival_rate, service_rate, server_list):
    """Run mmc_metrics for each server count. Unstable options are reported, not fatal."""
    # Validate lambda and mu once so a bad value fails the whole request.
    positive_number(arrival_rate, "Arrival rate (lambda)")
    positive_number(service_rate, "Service rate (mu)")
    if not isinstance(server_list, (list, tuple)) or len(server_list) == 0:
        raise ValidationError("Provide a non-empty list of server counts, e.g. [2, 3, 4].")
    if len(server_list) > 20:
        raise ValidationError("Compare at most 20 server counts at a time.")
    counts = sorted({positive_integer(c, "Server count", maximum=MAX_SERVERS) for c in server_list})

    results = []
    for c in counts:
        try:
            results.append(mmc_metrics(arrival_rate, service_rate, c))
        except ValidationError as error:
            lam = float(arrival_rate)
            mu = float(service_rate)
            results.append({
                "servers": c,
                "utilization": lam / (c * mu),
                "stable": False,
                "error": str(error),
            })
    return results
