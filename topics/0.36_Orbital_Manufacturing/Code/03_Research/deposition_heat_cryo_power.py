"""How much heat does laying atoms release, and what power does a 10 mK stage need to remove it? (topic 0.36, 2026-12-14).

The legacy SPEC_Orbital_Foundry_v1.md puts the 1-million-nozzle printer on a 10 mK dilution stage.
1. Physics: an atom that bonds into a solid gives up its cohesive energy as heat in the substrate (first law).
   This floor holds for any nozzle design; the nozzles' own electronics only add to it.
   Cohesive energies [recall, Kittel table]: Si 4.63 eV/atom, C (diamond) 7.37 eV/atom.
2. Rate: 4.7e11 atoms/s per nozzle x 1e6 nozzles (from atomic_print_throughput.py, the rate 3500 WPH needs).
3. Carnot bound on input power: W/Q = (T_hot - T_cold)/T_cold, with T_cold = 10 mK and T_hot = 40 K
   (the radiator of passive_radiator_floor.py) or 300 K.
4. Radiator area to reject that Carnot input at 40 K (best case, emissivity 1).
Dilution fridge cooling power near 10 mK is of order 10 uW [recall; order of magnitude only].
Not UET-distinct: first law, Carnot, Stefan-Boltzmann. Note: Doc/NOTE_DEPOSITION_HEAT_CRYO_POWER_2026-12-14.md.
"""
EV, SIGMA, T_CMB = 1.602176634e-19, 5.670374419e-8, 2.7255
RATE = 4.7e11 * 1e6          # atoms/s for 3500 WPH
T_COLD = 0.010
FRIDGE_10MK_W = 1e-5         # [recall] order of magnitude

def heat_load(e_coh_ev, rate=RATE):
    return e_coh_ev * EV * rate

def carnot_input(q, t_hot, t_cold=T_COLD):
    return q * (t_hot - t_cold) / t_cold

if __name__ == "__main__":
    for name, e in (("Si", 4.63), ("C", 7.37)):
        q = heat_load(e)
        print(f"{name}: heat at 10 mK {q:.3f} W = {q/FRIDGE_10MK_W:.1e} x a 10 uW dilution stage")
        for th in (40.0, 300.0):
            w = carnot_input(q, th)
            print(f"   Carnot input to {th:.0f} K: {w:.2e} W")
        w40 = carnot_input(q, 40.0)
        area = (w40 + q) / (SIGMA * (40.0 ** 4 - T_CMB ** 4))
        print(f"   radiator at 40 K for the Carnot reject heat: {area:.2e} m^2")
    print(f"rate one 10 uW stage can absorb (Si): {FRIDGE_10MK_W/(4.63*EV):.2e} atoms/s = {FRIDGE_10MK_W/(4.63*EV)/RATE:.1e} of the 3500 WPH rate")
