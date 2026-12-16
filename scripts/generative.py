"""Asymmetric report failure, selective flag loss and transport of calibration."""

from itertools import product
from math import fsum
from gnn_research.probability import posterior
from gnn_research.runtime import rng
from gnn_research.evaluation import binary_loss

SPEC = dict(
    question="When does using a provenance tag harm prediction after an unobserved change in its channel?",
    finding="Logarithmic loss under calibrated, ignored and transported provenance",
    limitation="The experiment supplies the changed channel to the recalibrated oracle. An operating system would have to estimate it.",
    baseline="ignore_flag",
    proposal="transported",
    direction="min",
    unit="nats per decision",
    development="source",
    heldout="shifted",
    roles={},
    parameters=dict(prior=0.4, accuracy=0.8, copy_rate=0.65, false_negative_cost=2.0),
)
BITS = (0, 1)
TAGS = ("copy", "fresh", "unknown")
SETTINGS = {
    "source": ((0.88, 0.93), (0.25, 0.10), (0.08, 0.25)),
    "shifted": ((0.12, 0.30), (0.08, 0.62), (0.55, 0.09)),
}


def report(truth, bit):
    a = SPEC["parameters"]["accuracy"]
    return a if truth == bit else 1 - a


def taglaw(state, copied, setting):
    quality, copy_missing, fresh_missing = SETTINGS[setting]
    miss = (copy_missing if copied else fresh_missing)[state]
    says_copy = quality[state] if copied else 1 - quality[state]
    return ((1 - miss) * says_copy, (1 - miss) * (1 - says_copy), miss)


def likelihood(state, first, last, tag, setting):
    p = SPEC["parameters"]["copy_rate"]
    return report(state, first) * fsum(
        (p * int(first == last) if c else (1 - p) * report(state, last))
        * (1 if tag is None else taglaw(state, c, setting)[TAGS.index(tag)])
        for c in BITS
    )


def forecast(first, last, tag, setting):
    p = SPEC["parameters"]["prior"]

    def belief(law):
        return posterior((1 - p, p), [law(x) for x in BITS])[1]

    return {
        "fresh_only": belief(lambda x: report(x, first) * report(x, last)),
        "ignore_flag": belief(lambda x: likelihood(x, first, last, None, setting)),
        "transported": belief(lambda x: likelihood(x, first, last, tag, "source")),
        "recalibrated": belief(lambda x: likelihood(x, first, last, tag, setting)),
    }


def loss(q, x):
    fee = SPEC["parameters"]["false_negative_cost"]
    act = q * fee > 1 - q
    return binary_loss(q, x)[0], (int(not x) if act else fee * x)


def exact(setting):
    totals = {}
    p = SPEC["parameters"]["prior"]
    for x, i, j, t in product(BITS, BITS, BITS, TAGS):
        w = (p if x else 1 - p) * likelihood(x, i, j, t, setting)
        for k, q in forecast(i, j, t, setting).items():
            totals[k] = totals.get(k, 0) + w * loss(q, x)[0]
    return totals


def world(seed, scenario):
    params = SPEC["parameters"]
    x = int(rng(seed, "state").random() < params["prior"])
    copy = rng(seed, "copy").random() < params["copy_rate"]

    def draw(k):
        return x ^ int(rng(seed, "report", k).random() >= params["accuracy"])

    i = draw(0)
    j = i if copy else draw(1)
    tag = rng(seed, "tag").choices(TAGS, taglaw(x, copy, scenario))[0]
    preds = forecast(i, j, tag, scenario)
    scores = {k: loss(q, x)[0] for k, q in preds.items()}
    return dict(
        scores=scores,
        public=dict(reports=[i, j], tag=tag, predictions=preds),
        truth=dict(state=x, copy=copy),
        recovery={
            **{k + "_cost": loss(q, x)[1] for k, q in preds.items()},
            **{k + "_brier": binary_loss(q, x)[1] for k, q in preds.items()},
            "missing": int(tag == "unknown"),
        },
    )


def microcase():
    return {
        "ignored_disagreement": forecast(0, 1, "copy", "source")["ignore_flag"],
        "prior": SPEC["parameters"]["prior"],
        **{s + "_" + k: v for s in SETTINGS for k, v in exact(s).items()},
    }
