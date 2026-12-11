# Same two-layer policy as ../cedar/policies.cedar, written in Rego v1.
# Mirrors Cedar semantics on purpose: allow iff >=1 permit and 0 forbids.
# permit/forbid sets carry the same IDs so audit reasons can be compared.
package edtek.policy

default allow := false

allow if {
	count(permit) > 0
	count(forbid) == 0
}

decision := {"allow": allow, "permits": permit, "forbids": forbid}

# ---- Profile layer ----
permit contains "profile-full-disclosure" if {
	input.action == "RevealAnswer"
	input.profile.disclosure == "full"
}

permit contains "profile-after-n" if {
	input.action == "RevealAnswer"
	input.profile.disclosure == "after_n"
	input.session.attempts >= input.profile.n
}

permit contains "session-override" if {
	input.action == "RevealAnswer"
	input.session.override.disclosure == "full"
	input.now < input.session.override.expires_at
}

permit contains "profile-hints" if {
	input.action == "GiveHint"
	input.profile.disclosure != "socratic_only"
}

permit contains "profile-calculator" if {
	input.action == "UseCalculator"
	input.profile.calculator == true
}

permit contains "profile-tangent" if {
	input.action == "OffTopicTangent"
	input.profile.scope != "strict"
}

# ---- Network bounds layer ----
forbid contains "network-no-calculator" if {
	input.action == "UseCalculator"
	input.bounds.calculator_allowed == false
}

forbid contains "network-max-hints" if {
	input.action == "RevealAnswer"
	input.bounds.max_disclosure == "hints_only"
}
