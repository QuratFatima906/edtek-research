// Hand-written stand-in for what the (internal) profile compiler would emit.
// Two layers: profile permits (teacher dials) and network-bound forbids.
// Cedar rule: any matching forbid beats every permit; no permit = deny.

// ---- Profile layer (teacher / branch dials) ----
@id("profile-full-disclosure")
permit (principal, action == Action::"RevealAnswer", resource)
when { context.profile.disclosure == "full" };

@id("profile-after-n")
permit (principal, action == Action::"RevealAnswer", resource)
when {
  context.profile.disclosure == "after_n" &&
  context.session.attempts >= context.profile.n
};

@id("session-override")
permit (principal, action == Action::"RevealAnswer", resource)
when {
  context.session has override &&
  context.session.override.disclosure == "full" &&
  context.now < context.session.override.expires_at
};

@id("profile-hints")
permit (principal, action == Action::"GiveHint", resource)
when { context.profile.disclosure != "socratic_only" };

@id("profile-calculator")
permit (principal, action == Action::"UseCalculator", resource)
when { context.profile.calculator };

@id("profile-tangent")
permit (principal, action == Action::"OffTopicTangent", resource)
when { context.profile.scope != "strict" };

// ---- Network bounds layer (head office; cannot be exceeded) ----
@id("network-no-calculator")
forbid (principal, action == Action::"UseCalculator", resource)
when { !context.bounds.calculator_allowed };

@id("network-max-hints")
forbid (principal, action == Action::"RevealAnswer", resource)
when { context.bounds.max_disclosure == "hints_only" };
