"""Batch Bayesian optimization when readings lose their candidate labels. Research code.

Separate from AxisForgeBO on purpose. A policy sees candidates, a menu of batches, slot
readings and messages. It never sees the placement of candidates in slots or the truth.
"""
from .questions import (Question, orders, anonymous, half_position, relative_order, position, full,
                        piecewise, library, joint_bits)
from .lab import Recorder, Simulator, IsolatedLab, Observation
from .posterior import FinitePosterior, GaussianMixture
from .policy import Costs, Planner, Scripted
from .session import Ledger, run
from .prior import matern52, axisforge_source
