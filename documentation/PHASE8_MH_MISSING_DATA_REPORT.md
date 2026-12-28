# Phase 8 — Maharashtra Missing Data Report

Categories requiring manual/authorized export because official portals use SPAs, WAFs (`HTTP 403`), or lack bulk CSV/PDF tables:
1. **Medical & Dental (MBBS/BDS):** DMER Maharashtra (`dmer.maharashtra.gov.in`), NMC (`nmc.org.in` returned `404`), MCC (`mcc.nic.in` returned `403`).
2. **Nursing:** Indian Nursing Council / Maharashtra Nursing Council / DMER.
3. **Polytechnic, MBA/MMS, MCA, B.Arch, BBA/BCA, Law:** `poly26.dtemaharashtra.gov.in`, `mba2025.mahacet.org.in`, `mca2025.mahacet.org.in`, `arch2025.mahacet.org.in` are client-rendered SPAs.
4. **Agriculture & Veterinary:** `mcaer.org` and `mafsu.ac.in` do not expose bulk college CSVs at root.
5. **Gadchiroli District Affiliated Colleges:** `unigug.ac.in/affcol` links to a 1-page GIS map PDF rather than a parseable college table.
