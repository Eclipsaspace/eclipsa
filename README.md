<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="brand/logo/eclipsa-stacked-white.svg">
    <img src="brand/logo/eclipsa-stacked-black.svg" alt="Eclipsa" width="360">
  </picture>
</p>

<p align="center"><b>Open simulations of data centers in orbit.</b><br>
Power, heat, mass, cost and real satellite orbits, with every number sourced.</p>

---

## What this is

Eclipsa is an open research project that asks a simple question with real physics:
**when does it make sense to run compute in orbit instead of on Earth?**

The name comes from the eclipse: the moment a satellite enters Earth's shadow and loses its
solar power. Getting that moment right is at the core of every number here.

## Roadmap

| Phase | Goal | Status |
|---|---|---|
| 1. Research | Real, sourced inputs: space solar, radiators, radiation on chips, launch cost, optical links ([research/inputs.md](research/inputs.md)) | v0 done |
| 2. Single module | Power, thermal and mass budget of one orbital compute module; cost per kWh vs a ground data center | planned |
| 3. Constellation | Real orbits from public TLE data (SGP4), eclipses, ground and inter-satellite links, latency | planned |
| 4. Sensitivity | Which assumptions decide the answer, e.g. launch price per kg | planned |
| 5. Publication | Interactive web calculator at eclipsa.space and a written study | planned |

## Principles

- Every input has a source. Every assumption is written down.
- Results are reproducible from this repository.
- Where data is not public, we say so and show the range.

## Links

- Web: [eclipsa.space](https://eclipsa.space)
- X: [@EclipsaSpace](https://x.com/EclipsaSpace)

## License

MIT
