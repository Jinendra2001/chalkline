"""KidTutor monthly model-cost estimate (S5 live test). Inputs: prices from E-009 (official Anthropic docs),
volumes are SIMULATED persona assumptions (U-001..U-005 + assumptions A-001..A-003). Reproduce: python cost_model.py"""
PRICE = {  # USD per million tokens, standard (non-batch, no caching). Source: E-009. Haiku 5.5 is the <=100K-prompt tier.
    "sonnet-5.5": (2.00, 10.00),
    "haiku-5.5": (0.10, 0.50),
    "opus-5.5": (4.00, 20.00),
}
students, sessions, turns = 20_000, 12, 10        # A-001: monthly active students; A-002: sessions/month; A-003: turns/session
in_tok, out_tok = 1_500, 350                      # A-004: avg input (system prompt + history + question) and output tokens per turn

def cost(model, scale=1.0, share=1.0):
    n = students * sessions * turns * scale * share
    pi, po = PRICE[model]
    return n * in_tok / 1e6 * pi + n * out_tok / 1e6 * po

base_turns = students * sessions * turns
print(f"turns/month: {base_turns:,}  input MTok: {base_turns*in_tok/1e6:,.0f}  output MTok: {base_turns*out_tok/1e6:,.0f}")
for m in PRICE:
    c = cost(m); print(f"{m:11s} ${c:>10,.0f}/month  ${c/students:6.3f}/student/month")
routed = cost("haiku-5.5", share=0.8) + cost("sonnet-5.5", share=0.2)
print(f"routed 80% haiku / 20% sonnet: ${routed:,.0f}/month  ${routed/students:.3f}/student/month")
print("sensitivity (volume x0.5 / x2) for routed:", f"${routed*0.5:,.0f} / ${routed*2:,.0f}")
# sanity check, second method: blended $/MTok for 1500 in + 350 out on sonnet-5.5
per_turn = (in_tok*2.00 + out_tok*10.00)/1e6
print(f"sanity: sonnet per turn ${per_turn:.5f} x {base_turns:,} turns = ${per_turn*base_turns:,.0f}")
