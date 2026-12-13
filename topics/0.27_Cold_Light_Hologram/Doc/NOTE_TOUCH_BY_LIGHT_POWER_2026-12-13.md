# Note: how much push a touchable light field needs (2026-12-13)

First Standard v2 record for topic 0.27, which is one of the author's future concepts (0.27–0.39, exploratory, no evidence level).
The goal is the author's: a projection you can feel. This note checks only the physics of pushing with light.
It does not judge the goal. AI-written, no claim, no data.
Values marked [recall] are textbook or general knowledge and have not been checked against a source.

## 1. Physics first, in words
- **What acts on what:**
  - Light carries momentum. When skin absorbs a beam of power P, it receives a force P/c; when it reflects the beam, 2P/c.
  - The energy that is not reflected becomes heat in the skin, or in any particles in the air.
- **Expected size before calculating:** c is very large, so the force per watt is tiny (3.3 nN per W absorbed). Feeling it needs enormous power.
- **The legacy README's "frozen light, entropy = 0":**
  - It is `LEGACY_UNREVIEWED` and AI-written.
  - Slowing light inside a medium does not change the momentum the beam delivers to skin in air. That is fixed by the power arriving and by c in air.
  - Light that is absorbed always produces entropy. So that route cannot remove the heating.

## 2. Numbers
- **Light needed to feel it:** a touch threshold of order 0.1–1 mN [recall] needs absorbed power P = F c = **30–300 kW**, or 15–150 kW if the beam is fully reflected.
- **Heating:** on 1 cm² of skin that is about 3×10⁶ times the flux of full sunlight (about 0.1 W/cm² [recall]). It would burn, not touch.
- **The field's working method, mid-air ultrasonic haptics [recall: phased ultrasound arrays, e.g. "UltraHaptics", 2013]:**
  - The same radiation-pressure law with the speed of sound, F = 2P/c_s and c_s = 343 m/s.
  - It needs only **0.02–0.17 W** for the same force, about 10⁶ times less, because c/c_s ≈ 9×10⁵.

## 3. Reading
- Within the parent action and the established physics UET keeps, light alone cannot make a touchable hologram at safe power. This is a fact about the speed of light, not about UET.
- The author's goal stays open by another carrier.
  - **Sound** gives the touch at low power.
  - **Light** gives the image.
  - Both are combined in field prototypes [recall, not read]. This is an AI observation, not a change to the author's concept.
- **Not UET-distinct.** The next step, if the author wants this concept developed, is a field map of mid-air haptics and volumetric displays (§16.1). It needs no download to start.
