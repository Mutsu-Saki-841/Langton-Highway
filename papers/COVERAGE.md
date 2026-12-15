# From the Chinese book to the English papers

[Series](README.md) · [Review notes](REVIEW.md) · [Verification guide](VERIFICATION.md) · [Book chapters and PDF pages](../guide/chapters.md)

The printed book has 39 chapters and five appendices. Its TeX sources contain **120 theorems, 55 lemmas, 30 propositions, 22 corollaries and six definitions**. The 233 identifiers below follow those source environments. The 184 explicit proof environments form a different count. Some arguments run in prose, and some results share a proof.

## Reading the concordance

Click a source filename to see its exact line. The English label marks the primary destination. A statement or its proof can continue under other labels. For instance, T155 also uses `ca:kernel`. Four results change editorial category between proposition and theorem (T034, T139, T147 and T153). Local numbering is independent in each volume.

**Rechecked** marks the 29 items flagged for revision in the earlier comparison and the previously corrected T110. These 30 items received a focused second reading against the book. **Compared** records the earlier statement comparison. **Definition** identifies a definition. None of these labels certifies a complete proof or gives a theorem a Lean verification status. Follow each paper's evidence guide for the scope of individual checks.

| Paper | Book chapters | Source entries | English environments | Figure files | Evidence |
|---|---|---:|---:|---:|---|
| [I](01-escape-times/main.pdf) | 36 | 8 | 8 | 2 | [Checks](01-escape-times/verification.md) |
| [II](02-local-legality/main.pdf) | 9–12, 14 | 48 | 52 | 5 | [Checks](02-local-legality/verification.md) |
| [III](03-finite-templates/main.pdf) | 15, 27 | 8 | 8 | 0 | [Checks](03-finite-templates/verification.md) |
| [IV](04-formal-languages/main.pdf) | 13, 16–19 | 35 | 40 | 19 | [Checks](04-formal-languages/verification.md) |
| [V](05-entropy-reconstruction/main.pdf) | 28–29, 32–34 | 27 | 30 | 17 | [Checks](05-entropy-reconstruction/verification.md) |
| [VI](06-spatial-growth/main.pdf) | 30–31, 35 | 16 | 18 | 6 | [Checks](06-spatial-growth/verification.md) |
| [VII](07-translation-classification/main.pdf) | 1–8, D | 46 | 49 | 14 | [Checks](07-translation-classification/verification.md) |
| [VIII](08-inverse-problems/main.pdf) | 20–26 | 45 | 69 | 27 | [Checks](08-inverse-problems/verification.md) |
| [Handbook](09-verification-handbook/main.pdf) | 37–39, A–C, E | 0 | 0 | 0 | [Checks](09-verification-handbook/verification.md) |

Across the papers, 90 figure files cover 89 distinct names. All 88 book body figure names occur. The English series adds `detour.pdf` and uses `front-sweeps.pdf` in two volumes. The book cover and part dividers are outside this comparison. A shared filename identifies the subject, not identical drawing instructions or licensing.

## Statement concordance

| ID | Book | Source | Type and label | Paper | English source | Primary label | Review |
|---|---|---|---|---|---|---|---|
| T001 | Ch.2 | [model.tex:51](../book/src/model.tex#L51) | `definition` | Paper VII | [01b-model-add3.tex:70](07-translation-classification/sections/01b-model-add3.tex#L70) | `p7:model-entry` | Definition |
| T002 | Ch.2 | [model.tex:63](../book/src/model.tex#L63) | `definition` (`model:nr`) | Paper VII | [01b-model-add3.tex:89](07-translation-classification/sections/01b-model-add3.tex#L89) | `p7:model-nr` | Definition |
| T003 | Ch.2 | [model.tex:77](../book/src/model.tex#L77) | `lem` (`model:feasible`) | Paper VII | [01b-model-add3.tex:110](07-translation-classification/sections/01b-model-add3.tex#L110) | `p7:model-feasible` | Compared |
| T004 | Ch.2 | [model.tex:84](../book/src/model.tex#L84) | `prop` (`model:key`) | Paper VII | [01b-model-add3.tex:126](07-translation-classification/sections/01b-model-add3.tex#L126) | `p7:model-key` | Compared |
| T005 | Ch.3 | [proof.tex:9](../book/src/proof.tex#L9) | `lem` (`proof:tail`) | Paper VII | [01b-model-add3.tex:173](07-translation-classification/sections/01b-model-add3.tex#L173) | `p7:proof-tail` | Compared |
| T006 | Ch.3 | [proof.tex:114](../book/src/proof.tex#L114) | `lem` (`proof:splice`) | Paper VII | [01-core-translation.tex:138](07-translation-classification/sections/01-core-translation.tex#L138) | `splice` | Rechecked |
| T007 | Ch.3 | [proof.tex:149](../book/src/proof.tex#L149) | `thm` (`proof:cycles`) | Paper VII | [01-core-translation.tex:212](07-translation-classification/sections/01-core-translation.tex#L212) | `rings` | Compared |
| T008 | Ch.3 | [order.tex:12](../book/src/order.tex#L12) | `thm` (`proof:tree`) | Paper VII | [02-order.tex:6](07-translation-classification/sections/02-order.tex#L6) | `tree-thm` | Compared |
| T009 | Ch.3 | [add3.tex:5](../book/src/add3.tex#L5) | `prop` (`add:ordercount`) | Paper VII | [01b-model-add3.tex:289](07-translation-classification/sections/01b-model-add3.tex#L289) | `p7:add-ordercount` | Compared |
| T010 | Ch.3 | [proof.tex:175](../book/src/proof.tex#L175) | `cor` (`proof:criterion`) | Paper VII | [01b-model-add3.tex:246](07-translation-classification/sections/01b-model-add3.tex#L246) | `p7:proof-criterion` | Compared |
| T011 | Ch.4 | [families.tex:79](../book/src/families.tex#L79) | `thm` (`fam:classification`) | Paper VII | [01-core-translation.tex:31](07-translation-classification/sections/01-core-translation.tex#L31) | `main` | Compared |
| T012 | Ch.4 | [families.tex:129](../book/src/families.tex#L129) | `cor` (`fam:minima`) | Paper VII | [01-core-translation.tex:38](07-translation-classification/sections/01-core-translation.tex#L38) | `smallest` | Compared |
| T013 | Ch.4 | [families.tex:200](../book/src/families.tex#L200) | `prop` (`fam:stationary`) | Paper VII | [01-core-translation.tex:434](07-translation-classification/sections/01-core-translation.tex#L434) | `frozen` | Compared |
| T014 | Ch.4 | [families.tex:267](../book/src/families.tex#L267) | `prop` | Paper VII | [01-core-translation.tex:407](07-translation-classification/sections/01-core-translation.tex#L407) | `p7:fam-stride10` | Compared |
| T015 | Ch.5 | [extrema.tex:29](../book/src/extrema.tex#L29) | `thm` (`ex:main`) | Paper VII | [01-core-translation.tex:543](07-translation-classification/sections/01-core-translation.tex#L543) | `sharp` | Compared |
| T016 | Ch.5 | [extrema.tex:89](../book/src/extrema.tex#L89) | `lem` (`ex:matches`) | Paper VII | [01-core-translation.tex:589](07-translation-classification/sections/01-core-translation.tex#L589) | `p7:ex-matches` | Compared |
| T017 | Ch.5 | [extrema.tex:271](../book/src/extrema.tex#L271) | `thm` (`ex:scaling`) | Paper VII | [01-core-translation.tex:717](07-translation-classification/sections/01-core-translation.tex#L717) | `uniform` | Compared |
| T018 | Ch.6 | [budget.tex:45](../book/src/budget.tex#L45) | `thm` (`bu:root`) | Paper VII | [03b-add6-budget-cutoff.tex:21](07-translation-classification/sections/03b-add6-budget-cutoff.tex#L21) | `p7:bu-root` | Compared |
| T019 | Ch.6 | [budget.tex:113](../book/src/budget.tex#L113) | `thm` (`bu:positive`) | Paper VII | [03-budget.tex:31](07-translation-classification/sections/03-budget.tex#L31) | `X` | Compared |
| T020 | Ch.6 | [budget-rest.tex:19](../book/src/budget-rest.tex#L19) | `thm` (`bu:large`) | Paper VII | [03-budget.tex:57](07-translation-classification/sections/03-budget.tex#L57) | `tworays` | Compared |
| T021 | Ch.6 | [budget-rest.tex:106](../book/src/budget-rest.tex#L106) | `cor` (`bu:ten`) | Paper VII | [03b-add6-budget-cutoff.tex:156](07-translation-classification/sections/03b-add6-budget-cutoff.tex#L156) | `p7:bu-ten` | Compared |
| T022 | Ch.6 | [budget-affine.tex:5](../book/src/budget-affine.tex#L5) | `thm` (`bu:gamma`) | Paper VII | [04-envelope.tex:6](07-translation-classification/sections/04-envelope.tex#L6) | `bound` | Compared |
| T023 | Ch.6 | [budget-affine.tex:42](../book/src/budget-affine.tex#L42) | `cor` (`bu:uniform`) | Paper VII | [04-envelope.tex:41](07-translation-classification/sections/04-envelope.tex#L41) | `p7:bu-uniform` | Compared |
| T024 | Ch.6 | [budget-affine.tex:82](../book/src/budget-affine.tex#L82) | `thm` (`bu:planes`) | Paper VII | [04-envelope.tex:74](07-translation-classification/sections/04-envelope.tex#L74) | `planes` | Compared |
| T025 | Ch.6 | [add6.tex:11](../book/src/add6.tex#L11) | `thm` (`add:onset`) | Paper VII | [03b-add6-budget-cutoff.tex:237](07-translation-classification/sections/03b-add6-budget-cutoff.tex#L237) | `p7:add-onset` | Compared |
| T026 | Ch.6 | [add6.tex:61](../book/src/add6.tex#L61) | `thm` (`add:second`) | Paper VII | [03b-add6-budget-cutoff.tex:313](07-translation-classification/sections/03b-add6-budget-cutoff.tex#L313) | `p7:add-second` | Compared |
| T027 | Ch.7 | [joint.tex:36](../book/src/joint.tex#L36) | `lem` (`jo:dom`) | Paper VII | [05-joint.tex:23](07-translation-classification/sections/05-joint.tex#L23) | `dominance` | Compared |
| T028 | Ch.7 | [joint.tex:106](../book/src/joint.tex#L106) | `thm` (`jo:err`) | Paper VII | [05b-error.tex:7](07-translation-classification/sections/05b-error.tex#L7) | `error` | Compared |
| T029 | Ch.7 | [joint-interval.tex:5](../book/src/joint-interval.tex#L5) | `thm` (`jo:eqband`) | Paper VII | [07b-joint-add7-random.tex:73](07-translation-classification/sections/07b-joint-add7-random.tex#L73) | `p7:jo-eqband` | Compared |
| T030 | Ch.7 | [joint-interval.tex:56](../book/src/joint-interval.tex#L56) | `prop` (`jo:377`) | Paper VII | [07b-joint-add7-random.tex:148](07-translation-classification/sections/07b-joint-add7-random.tex#L148) | `p7:jo-377` | Compared |
| T031 | Ch.7 | [joint-rest.tex:32](../book/src/joint-rest.tex#L32) | `thm` (`jo:menu`) | Paper VII | [07b-joint-add7-random.tex:220](07-translation-classification/sections/07b-joint-add7-random.tex#L220) | `p7:jo-menu` | Compared |
| T032 | Ch.7 | [inverse.tex:36](../book/src/inverse.tex#L36) | `thm` (`jo:decode`) | Paper VII | [06-inverse.tex:16](07-translation-classification/sections/06-inverse.tex#L16) | `recover` | Rechecked |
| T033 | Ch.7 | [inverse.tex:71](../book/src/inverse.tex#L71) | `thm` (`jo:pair`) | Paper VII | [06-inverse.tex:117](07-translation-classification/sections/06-inverse.tex#L117) | `p7:jo-pair` | Compared |
| T034 | Ch.7 | [inverse.tex:111](../book/src/inverse.tex#L111) | `prop` (`jo:common`) | Paper VII | [07-exact.tex:20](07-translation-classification/sections/07-exact.tex#L20) | `common` | Compared |
| T035 | Ch.7 | [inverse.tex:131](../book/src/inverse.tex#L131) | `thm` (`jo:tests`) | Paper VII | [07-exact.tex:59](07-translation-classification/sections/07-exact.tex#L59) | `basis` | Compared |
| T036 | Ch.7 | [extension.tex:36](../book/src/extension.tex#L36) | `thm` (`jo:observation`) | Paper VII | [08-extension.tex:50](07-translation-classification/sections/08-extension.tex#L50) | `observe` | Compared |
| T037 | Ch.7 | [extension.tex:91](../book/src/extension.tex#L91) | `thm` (`jo:scalar`) | Paper VII | [08-extension.tex:100](07-translation-classification/sections/08-extension.tex#L100) | `p7:jo-scalar` | Compared |
| T038 | Ch.7 | [extension-transfer.tex:5](../book/src/extension-transfer.tex#L5) | `thm` (`jo:transfer`) | Paper VII | [08-extension.tex:143](07-translation-classification/sections/08-extension.tex#L143) | `transfer-thm` | Rechecked |
| T039 | Ch.7 | [extension-tests.tex:15](../book/src/extension-tests.tex#L15) | `thm` (`jo:four`) | Paper VII | [07-exact.tex:114](07-translation-classification/sections/07-exact.tex#L114) | `four` | Rechecked |
| T040 | Ch.7 | [extension-tests.tex:57](../book/src/extension-tests.tex#L57) | `thm` (`jo:fivetests`) | Paper VII | [08-extension.tex:293](07-translation-classification/sections/08-extension.tex#L293) | `p7:jo-fivetests` | Compared |
| T041 | Ch.7 | [add7.tex:5](../book/src/add7.tex#L5) | `thm` (`add:order`) | Paper VII | [07b-joint-add7-random.tex:335](07-translation-classification/sections/07b-joint-add7-random.tex#L335) | `p7:add-order` | Compared |
| T042 | Ch.8 | [random.tex:11](../book/src/random.tex#L11) | `prop` (`prob:contact`) | Paper VII | [01-core-translation.tex:772](07-translation-classification/sections/01-core-translation.tex#L772) | `density` | Compared |
| T043 | Ch.8 | [random.tex:34](../book/src/random.tex#L34) | `thm` (`prob:moments`) | Paper VII | [01-core-translation.tex:805](07-translation-classification/sections/01-core-translation.tex#L805) | `p7:prob-moments` | Compared |
| T044 | Ch.9 | [local.tex:9](../book/src/local.tex#L9) | `thm` (`ni:suffix`) | Paper II | [01-intro.tex:18](02-local-legality/sections/01-intro.tex#L18) | `t:suffix` | Rechecked |
| T045 | Ch.9 | [local.tex:17](../book/src/local.tex#L17) | `thm` (`ni:entry`) | Paper II | [01-intro.tex:26](02-local-legality/sections/01-intro.tex#L26) | `t:entry` | Compared |
| T046 | Ch.9 | [local.tex:45](../book/src/local.tex#L45) | `lem` (`ni:graph`) | Paper II | [02-nine-potential.tex:8](02-local-legality/sections/02-nine-potential.tex#L8) | `l:graph` | Compared |
| T047 | Ch.9 | [local.tex:80](../book/src/local.tex#L80) | `lem` (`ni:falllem`) | Paper II | [02-nine-potential.tex:36](02-local-legality/sections/02-nine-potential.tex#L36) | `l:descent` | Compared |
| T048 | Ch.9 | [local.tex:97](../book/src/local.tex#L97) | `cor` (`ni:attract`) | Paper II | [02-nine-potential.tex:52](02-local-legality/sections/02-nine-potential.tex#L52) | `ni:attract` | Compared |
| T049 | Ch.9 | [local-control.tex:5](../book/src/local-control.tex#L5) | `lem` (`ni:standard`) | Paper II | [02-nine-potential.tex:64](02-local-legality/sections/02-nine-potential.tex#L64) | `l:standardpass` | Compared |
| T050 | Ch.9 | [local-control.tex:18](../book/src/local-control.tex#L18) | `thm` (`ni:linear`) | Paper II | [02-nine-potential.tex:73](02-local-legality/sections/02-nine-potential.tex#L73) | `t:global` | Compared |
| T051 | Ch.9 | [local-control.tex:44](../book/src/local-control.tex#L44) | `cor` (`ni:family`) | Paper II | [02-nine-potential.tex:98](02-local-legality/sections/02-nine-potential.tex#L98) | `ni:family` | Compared |
| T052 | Ch.9 | [local-control.tex:54](../book/src/local-control.tex#L54) | `cor` | Paper II | [02-nine-potential.tex:105](02-local-legality/sections/02-nine-potential.tex#L105) | `ni:freq` | Compared |
| T053 | Ch.9 | [local-compact.tex:75](../book/src/local-compact.tex#L75) | `thm` (`ni:sparse`) | Paper II | [02b-compact-lean.tex:80](02-local-legality/sections/02b-compact-lean.tex#L80) | `ni:sparse` | Compared |
| T054 | Ch.9 | [local-entry.tex:26](../book/src/local-entry.tex#L26) | `lem` (`ni:return`) | Paper II | [03-nine-entry.tex:21](02-local-legality/sections/03-nine-entry.tex#L21) | `l:return` | Compared |
| T055 | Ch.9 | [local-entry.tex:61](../book/src/local-entry.tex#L61) | `prop` (`ni:mu`) | Paper II | [03-nine-entry.tex:63](02-local-legality/sections/03-nine-entry.tex#L63) | `p:mu` | Compared |
| T056 | Ch.9 | [local-eight.tex:3](../book/src/local-eight.tex#L3) | `thm` (`ni:16`) | Paper II | [03b-trees-and-threshold.tex:95](02-local-legality/sections/03b-trees-and-threshold.tex#L95) | `ni:16` | Compared |
| T057 | Ch.10 | [sharp.tex:9](../book/src/sharp.tex#L9) | `thm` (`sh:guard`) | Paper II | [04b-conversion-14.tex:4](02-local-legality/sections/04b-conversion-14.tex#L4) | `t:guard` | Compared |
| T058 | Ch.10 | [sharp.tex:41](../book/src/sharp.tex#L41) | `thm` (`sh:sharp`) | Paper II | [04b-conversion-14.tex:30](02-local-legality/sections/04b-conversion-14.tex#L30) | `t:sharp` | Compared |
| T059 | Ch.10 | [sharp-returns.tex:5](../book/src/sharp-returns.tex#L5) | `definition` | Paper II | [04d-sharp-returns.tex:5](02-local-legality/sections/04d-sharp-returns.tex#L5) | `sh:retdef` | Definition |
| T060 | Ch.10 | [sharp-returns.tex:27](../book/src/sharp-returns.tex#L27) | `thm` (`sh:return`) | Paper II | [04d-sharp-returns.tex:26](02-local-legality/sections/04d-sharp-returns.tex#L26) | `sh:return` | Compared |
| T061 | Ch.10 | [sharp-returns.tex:52](../book/src/sharp-returns.tex#L52) | `prop` (`sh:sector`) | Paper II | [04d-sharp-returns.tex:51](02-local-legality/sections/04d-sharp-returns.tex#L51) | `sh:sector` | Compared |
| T062 | Ch.10 | [sharp-affine.tex:9](../book/src/sharp-affine.tex#L9) | `thm` (`sh:affine`) | Paper II | [04e-sharp-affine.tex:9](02-local-legality/sections/04e-sharp-affine.tex#L9) | `sh:affine` | Compared |
| T063 | Ch.10 | [sharp-affine.tex:113](../book/src/sharp-affine.tex#L113) | `lem` (`sh:guard2`) | Paper II | [04e-sharp-affine.tex:113](02-local-legality/sections/04e-sharp-affine.tex#L113) | `sh:guard2` | Compared |
| T064 | Ch.10 | [sharp-geometry.tex:5](../book/src/sharp-geometry.tex#L5) | `lem` (`sh:tower`) | Paper II | [04e-sharp-affine.tex:154](02-local-legality/sections/04e-sharp-affine.tex#L154) | `sh:tower` | Compared |
| T065 | Ch.10 | [sharp-geometry.tex:29](../book/src/sharp-geometry.tex#L29) | `lem` (`sh:descent`) | Paper II | [04e-sharp-affine.tex:178](02-local-legality/sections/04e-sharp-affine.tex#L178) | `sh:descent` | Compared |
| T066 | Ch.10 | [sharp-geometry.tex:69](../book/src/sharp-geometry.tex#L69) | `cor` (`sh:second`) | Paper II | [04e-sharp-affine.tex:218](02-local-legality/sections/04e-sharp-affine.tex#L218) | `sh:second` | Compared |
| T067 | Ch.10 | [sharp-fourth.tex:5](../book/src/sharp-fourth.tex#L5) | `thm` (`sh:four`) | Paper II | [04f-sharp-fourth.tex:5](02-local-legality/sections/04f-sharp-fourth.tex#L5) | `sh:four` | Compared |
| T068 | Ch.10 | [sharp-finite.tex:5](../book/src/sharp-finite.tex#L5) | `thm` (`sh:finitecost`) | Paper II | [A02-endpoints.tex:5](02-local-legality/sections/A02-endpoints.tex#L5) | `sh:finitecost` | Compared |
| T069 | Ch.10 | [sharp-balance.tex:9](../book/src/sharp-balance.tex#L9) | `thm` (`sh:bestdef`) | Paper II | [04a-local-deficit.tex:8](02-local-legality/sections/04a-local-deficit.tex#L8) | `t:deficit` | Compared |
| T070 | Ch.10 | [sharp-balance.tex:53](../book/src/sharp-balance.tex#L53) | `prop` (`sh:spiral`) | Paper II | [04a-local-deficit.tex:39](02-local-legality/sections/04a-local-deficit.tex#L39) | `p:spiral` | Compared |
| T071 | Ch.11 | [ratio.tex:17](../book/src/ratio.tex#L17) | `thm` (`car:small`) | Paper II | [05a-ratio-main.tex:17](02-local-legality/sections/05a-ratio-main.tex#L17) | `car:small` | Compared |
| T072 | Ch.11 | [ratio.tex:69](../book/src/ratio.tex#L69) | `thm` (`car:long`) | Paper II | [05a-ratio-main.tex:69](02-local-legality/sections/05a-ratio-main.tex#L69) | `car:long` | Compared |
| T073 | Ch.11 | [ratio.tex:88](../book/src/ratio.tex#L88) | `cor` (`car:limit`) | Paper II | [05a-ratio-main.tex:86](02-local-legality/sections/05a-ratio-main.tex#L86) | `car:limit` | Compared |
| T074 | Ch.11 | [ratio-witness.tex:9](../book/src/ratio-witness.tex#L9) | `lem` (`car:runs`) | Paper II | [05a-ratio-main.tex:120](02-local-legality/sections/05a-ratio-main.tex#L120) | `car:runs` | Compared |
| T075 | Ch.11 | [ratio-upper.tex:66](../book/src/ratio-upper.tex#L66) | `lem` (`car:labels`) | Paper II | [05b-ratio-upper-short.tex:61](02-local-legality/sections/05b-ratio-upper-short.tex#L61) | `car:labels` | Compared |
| T076 | Ch.11 | [ratio-folds.tex:3](../book/src/ratio-folds.tex#L3) | `prop` (`car:three`) | Paper II | [05c-ratio-folds-audit.tex:3](02-local-legality/sections/05c-ratio-folds-audit.tex#L3) | `car:three` | Compared |
| T077 | Ch.12 | [balance.tex:17](../book/src/balance.tex#L17) | `thm` (`cb:gap`) | Paper II | [06-balance-intro.tex:9](02-local-legality/sections/06-balance-intro.tex#L9) | `b:gap` | Compared |
| T078 | Ch.12 | [balance.tex:38](../book/src/balance.tex#L38) | `thm` (`cb:poly`) | Paper II | [06a-balance-results.tex:5](02-local-legality/sections/06a-balance-results.tex#L5) | `b:joint` | Compared |
| T079 | Ch.12 | [balance.tex:48](../book/src/balance.tex#L48) | `thm` (`cb:middle`) | Paper II | [06a-balance-results.tex:20](02-local-legality/sections/06a-balance-results.tex#L20) | `b:middle` | Compared |
| T080 | Ch.12 | [balance-long.tex:16](../book/src/balance-long.tex#L16) | `prop` (`cb:fixed`) | Paper II | [06d-balance-long.tex:13](02-local-legality/sections/06d-balance-long.tex#L13) | `b:fixed` | Compared |
| T081 | Ch.12 | [balance-long.tex:25](../book/src/balance-long.tex#L25) | `thm` (`cb:long`) | Paper II | [06a-balance-results.tex:46](02-local-legality/sections/06a-balance-results.tex#L46) | `b:long` | Compared |
| T082 | Ch.13 | [language.tex:9](../book/src/language.tex#L9) | `thm` (`lng:class`) | Paper IV | [01a-language-main.tex:16](04-formal-languages/sections/01a-language-main.tex#L16) | `t:languages` | Rechecked |
| T083 | Ch.13 | [language.tex:23](../book/src/language.tex#L23) | `thm` (`lng:count`) | Paper IV | [01a-language-main.tex:33](04-formal-languages/sections/01a-language-main.tex#L33) | `t:series` | Compared |
| T084 | Ch.13 | [language.tex:57](../book/src/language.tex#L57) | `lem` (`lng:index`) | Paper IV | [language-nine.tex:20](04-formal-languages/sections/language-nine.tex#L20) | `l:index` | Compared |
| T085 | Ch.13 | [language-fold.tex:33](../book/src/language-fold.tex#L33) | `lem` (`lng:twice`) | Paper IV | [language-ten.tex:35](04-formal-languages/sections/language-ten.tex#L35) | `l:fold` | Compared |
| T086 | Ch.13 | [language-fold.tex:83](../book/src/language-fold.tex#L83) | `lem` (`lng:clip`) | Paper IV | [language-gaps.tex:24](04-formal-languages/sections/language-gaps.tex#L24) | `l:gap` | Compared |
| T087 | Ch.14 | [delay.tex:9](../book/src/delay.tex#L9) | `thm` (`de:class`) | Paper II | [07a-delay-class.tex:7](02-local-legality/sections/07a-delay-class.tex#L7) | `de:class` | Compared |
| T088 | Ch.14 | [delay.tex:34](../book/src/delay.tex#L34) | `lem` (`de:remote`) | Paper II | [07a-delay-class.tex:35](02-local-legality/sections/07a-delay-class.tex#L35) | `de:remote` | Rechecked |
| T089 | Ch.14 | [delay.tex:93](../book/src/delay.tex#L93) | `thm` (`de:many`) | Paper II | [07a-delay-class.tex:99](02-local-legality/sections/07a-delay-class.tex#L99) | `de:many` | Compared |
| T090 | Ch.14 | [delay.tex:126](../book/src/delay.tex#L126) | `cor` (`de:der`) | Paper II | [07a-delay-class.tex:133](02-local-legality/sections/07a-delay-class.tex#L133) | `de:der` | Compared |
| T091 | Ch.14 | [delay-front.tex:15](../book/src/delay-front.tex#L15) | `prop` (`de:cut`) | Paper II | [07b-delay-front-active.tex:15](02-local-legality/sections/07b-delay-front-active.tex#L15) | `de:cut` | Compared |
| T092 | Ch.14 | [delay-front.tex:63](../book/src/delay-front.tex#L63) | `thm` (`de:vel`) | Paper II | [07b-delay-front-active.tex:61](02-local-legality/sections/07b-delay-front-active.tex#L61) | `de:vel` | Compared |
| T093 | Ch.14 | [delay-active.tex:5](../book/src/delay-active.tex#L5) | `thm` (`de:28`) | Paper II | [07b-delay-front-active.tex:124](02-local-legality/sections/07b-delay-front-active.tex#L124) | `de:28` | Compared |
| T094 | Ch.14 | [delay-active.tex:34](../book/src/delay-active.tex#L34) | `thm` (`de:61`) | Paper II | [07b-delay-front-active.tex:156](02-local-legality/sections/07b-delay-front-active.tex#L156) | `de:61` | Compared |
| T095 | Ch.14 | [add14.tex:12](../book/src/add14.tex#L12) | `thm` (`add:threepotential`) | Paper II | [07c-add14-barriers.tex:12](02-local-legality/sections/07c-add14-barriers.tex#L12) | `add:threepotential` | Compared |
| T096 | Ch.14 | [add14.tex:19](../book/src/add14.tex#L19) | `thm` (`add:generalpotential`) | Paper II | [07c-add14-barriers.tex:19](02-local-legality/sections/07c-add14-barriers.tex#L19) | `add:generalpotential` | Compared |
| T097 | Ch.15 | [normal.tex:21](../book/src/normal.tex#L21) | `thm` (`cnorm:main`) | Paper III | [02-cuts-gaps.tex:13](03-finite-templates/sections/02-cuts-gaps.tex#L13) | `cnorm:main` | Compared |
| T098 | Ch.15 | [normal.tex:88](../book/src/normal.tex#L88) | `lem` (`cnorm:change`) | Paper III | [02-cuts-gaps.tex:46](03-finite-templates/sections/02-cuts-gaps.tex#L46) | `cnorm:change` | Compared |
| T099 | Ch.15 | [normal-time.tex:8](../book/src/normal-time.tex#L8) | `thm` (`cnorm:prefix`) | Paper III | [04-prefix-radius.tex:5](03-finite-templates/sections/04-prefix-radius.tex#L5) | `cnorm:prefix` | Compared |
| T100 | Ch.15 | [normal-clip.tex:7](../book/src/normal-clip.tex#L7) | `thm` (`cnorm:box`) | Paper III | [05-dichotomy.tex:5](03-finite-templates/sections/05-dichotomy.tex#L5) | `cnorm:box` | Compared |
| T101 | Ch.15 | [normal-clip.tex:128](../book/src/normal-clip.tex#L128) | `cor` (`cnorm:affine`) | Paper III | [05-dichotomy.tex:63](03-finite-templates/sections/05-dichotomy.tex#L63) | `cnorm:affine` | Compared |
| T102 | Ch.15 | [normal-clip.tex:160](../book/src/normal-clip.tex#L160) | `prop` (`cnorm:ray`) | Paper III | [05-dichotomy.tex:81](03-finite-templates/sections/05-dichotomy.tex#L81) | `cnorm:ray` | Compared |
| T103 | Ch.16 | [profiles.tex:19](../book/src/profiles.tex#L19) | `thm` (`cprof:short`) | Paper IV | [02a-profiles-main.tex:19](04-formal-languages/sections/02a-profiles-main.tex#L19) | `t:entropy` | Compared |
| T104 | Ch.16 | [profiles.tex:131](../book/src/profiles.tex#L131) | `lem` (`cprof:admit`) | Paper IV | [profiles-ports.tex:38](04-formal-languages/sections/profiles-ports.tex#L38) | `l:admit` | Rechecked |
| T105 | Ch.16 | [profiles.tex:154](../book/src/profiles.tex#L154) | `lem` (`cprof:assemble`) | Paper IV | [profiles-ports.tex:49](04-formal-languages/sections/profiles-ports.tex#L49) | `l:assemble` | Compared |
| T106 | Ch.16 | [profiles-entropy.tex:54](../book/src/profiles-entropy.tex#L54) | `cor` (`cprof:common`) | Paper IV | [profiles-partitions.tex:34](04-formal-languages/sections/profiles-partitions.tex#L34) | `c:shared` | Compared |
| T107 | Ch.16 | [profiles-entropy.tex:69](../book/src/profiles-entropy.tex#L69) | `thm` (`cprof:zero`) | Paper IV | [02a-profiles-main.tex:34](04-formal-languages/sections/02a-profiles-main.tex#L34) | `t:small` | Compared |
| T108 | Ch.16 | [profiles-entropy.tex:138](../book/src/profiles-entropy.tex#L138) | `prop` (`cprof:tile`) | Paper IV | [profiles-tiles.tex:9](04-formal-languages/sections/profiles-tiles.tex#L9) | `p:tile` | Compared |
| T109 | Ch.16 | [profiles-entropy.tex:189](../book/src/profiles-entropy.tex#L189) | `cor` (`cprof:expfiber`) | Paper IV | [profiles-tiles.tex:32](04-formal-languages/sections/profiles-tiles.tex#L32) | `c:many` | Compared |
| T110 | Ch.16 | [profiles-long.tex:3](../book/src/profiles-long.tex#L3) | `thm` (`cprof:poly`) | Paper IV | [02a-profiles-main.tex:38](04-formal-languages/sections/02a-profiles-main.tex#L38) | `t:poly` | Rechecked |
| T111 | Ch.16 | [profiles-long.tex:23](../book/src/profiles-long.tex#L23) | `lem` (`cprof:price`) | Paper IV | [profiles-budget.tex:7](04-formal-languages/sections/profiles-budget.tex#L7) | `l:price` | Compared |
| T112 | Ch.16 | [profiles-long.tex:162](../book/src/profiles-long.tex#L162) | `cor` (`cprof:vary`) | Paper IV | [profiles-budget.tex:73](04-formal-languages/sections/profiles-budget.tex#L73) | `c:budgetgrowth` | Compared |
| T113 | Ch.16 | [profiles-middle.tex:6](../book/src/profiles-middle.tex#L6) | `thm` (`cprof:middlethm`) | Paper IV | [profiles-middle.tex:5](04-formal-languages/sections/profiles-middle.tex#L5) | `t:middle` | Compared |
| T114 | Ch.17 | [nine-profiles.tex:20](../book/src/nine-profiles.tex#L20) | `thm` (`c9:main`) | Paper IV | [03a-nine-profiles-main.tex:11](04-formal-languages/sections/03a-nine-profiles-main.tex#L11) | `thm:main` | Rechecked |
| T115 | Ch.17 | [nine-profiles.tex:36](../book/src/nine-profiles.tex#L36) | `thm` (`c9:layers`) | Paper IV | [03a-nine-profiles-main.tex:44](04-formal-languages/sections/03a-nine-profiles-main.tex#L44) | `thm:sharp` | Rechecked |
| T116 | Ch.17 | [nine-profiles.tex:77](../book/src/nine-profiles.tex#L77) | `lem` (`c9:graph`) | Paper IV | [nine-cover.tex:30](04-formal-languages/sections/nine-cover.tex#L30) | `lem:graph` | Compared |
| T117 | Ch.17 | [nine-profiles.tex:95](../book/src/nine-profiles.tex#L95) | `lem` (`c9:runs`) | Paper IV | [nine-cover.tex:78](04-formal-languages/sections/nine-cover.tex#L78) | `lem:runs` | Compared |
| T118 | Ch.17 | [nine-profiles.tex:139](../book/src/nine-profiles.tex#L139) | `lem` (`c9:matrix`) | Paper IV | [nine-histograms.tex:41](04-formal-languages/sections/nine-histograms.tex#L41) | `lem:score` | Rechecked |
| T119 | Ch.17 | [nine-profiles.tex:175](../book/src/nine-profiles.tex#L175) | `thm` (`c9:geometry`) | Paper IV | [nine-geometry.tex:11](04-formal-languages/sections/nine-geometry.tex#L11) | `thm:geometry` | Compared |
| T120 | Ch.17 | [nine-profiles.tex:246](../book/src/nine-profiles.tex#L246) | `lem` (`c9:chargelem`) | Paper IV | [nine-geometry.tex:217](04-formal-languages/sections/nine-geometry.tex#L217) | `lem:marks` | Compared |
| T121 | Ch.17 | [nine-profiles.tex:291](../book/src/nine-profiles.tex#L291) | `lem` (`c9:stem`) | Paper IV | [nine-p-upper.tex:8](04-formal-languages/sections/nine-p-upper.tex#L8) | `lem:stem` | Compared |
| T122 | Ch.17 | [nine-profiles.tex:364](../book/src/nine-profiles.tex#L364) | `lem` (`c9:account`) | Paper IV | [nine-ports.tex:122](04-formal-languages/sections/nine-ports.tex#L122) | `lem:account` | Compared |
| T123 | Ch.18 | [nine-words.tex:26](../book/src/nine-words.tex#L26) | `thm` (`c9:w:shift`) | Paper IV | [04a-nine-words-main.tex:34](04-formal-languages/sections/04a-nine-words-main.tex#L34) | `thm:shifts` | Compared |
| T124 | Ch.18 | [nine-words.tex:35](../book/src/nine-words.tex#L35) | `thm` (`c9:w:growth`) | Paper IV | [04a-nine-words-main.tex:48](04-formal-languages/sections/04a-nine-words-main.tex#L48) | `thm:finite` | Compared |
| T125 | Ch.18 | [nine-words.tex:121](../book/src/nine-words.tex#L121) | `lem` (`c9:w:cost`) | Paper IV | [nine-walks.tex:23](04-formal-languages/sections/nine-walks.tex#L23) | `lem:cost` | Compared |
| T126 | Ch.18 | [nine-words.tex:337](../book/src/nine-words.tex#L337) | `thm` (`c9:w:recognize`) | Paper IV | [04a-nine-words-main.tex:81](04-formal-languages/sections/04a-nine-words-main.tex#L81) | `thm:recognition` | Compared |
| T127 | Ch.18 | [nine-words.tex:437](../book/src/nine-words.tex#L437) | `lem` (`c9:w:pump`) | Paper IV | [nine-w-grammar.tex:24](04-formal-languages/sections/nine-w-grammar.tex#L24) | `lem:pump` | Compared |
| T128 | Ch.19 | [nine-resources.tex:19](../book/src/nine-resources.tex#L19) | `thm` (`c9:r:frontier`) | Paper IV | [05a-nine-resources-main.tex:39](04-formal-languages/sections/05a-nine-resources-main.tex#L39) | `thm:upper` | Compared |
| T129 | Ch.19 | [nine-resources.tex:39](../book/src/nine-resources.tex#L39) | `thm` (`c9:r:weight`) | Paper IV | [05a-nine-resources-main.tex:66](04-formal-languages/sections/05a-nine-resources-main.tex#L66) | `thm:weight` | Compared |
| T130 | Ch.19 | [nine-resources.tex:63](../book/src/nine-resources.tex#L63) | `thm` (`c9:r:many`) | Paper IV | [05a-nine-resources-main.tex:132](04-formal-languages/sections/05a-nine-resources-main.tex#L132) | `thm:many` | Compared |
| T131 | Ch.19 | [nine-resources.tex:165](../book/src/nine-resources.tex#L165) | `lem` (`c9:r:contact`) | Paper IV | [nine-r-contact.tex:56](04-formal-languages/sections/nine-r-contact.tex#L56) | `lem:contact` | Compared |
| T132 | Ch.19 | [nine-resources.tex:303](../book/src/nine-resources.tex#L303) | `thm` (`c9:r:level`) | Paper IV | [05a-nine-resources-main.tex:101](04-formal-languages/sections/05a-nine-resources-main.tex#L101) | `thm:level` | Compared |
| T133 | Ch.20 | [few.tex:20](../book/src/few.tex#L20) | `thm` (`cu:lower`) | Paper VIII | [01a-few-main.tex:25](08-inverse-problems/sections/01a-few-main.tex#L25) | `t:inverse` | Compared |
| T134 | Ch.20 | [few.tex:28](../book/src/few.tex#L28) | `thm` (`cu:clock`) | Paper VIII | [01a-few-main.tex:42](08-inverse-problems/sections/01a-few-main.tex#L42) | `t:clock` | Compared |
| T135 | Ch.20 | [few.tex:60](../book/src/few.tex#L60) | `lem` (`cu:move`) | Paper VIII | [few-gap.tex:17](08-inverse-problems/sections/few-gap.tex#L17) | `l:cut` | Compared |
| T136 | Ch.20 | [few-partition.tex:97](../book/src/few-partition.tex#L97) | `thm` (`cu:max`) | Paper VIII | [few-max.tex:12](08-inverse-problems/sections/few-max.tex#L12) | `t:max` | Compared |
| T137 | Ch.20 | [few-entry.tex:25](../book/src/few-entry.tex#L25) | `cor` (`cu:words`) | Paper VIII | [few-clock.tex:25](08-inverse-problems/sections/few-clock.tex#L25) | `c:multi` | Compared |
| T138 | Ch.20 | [few-radius.tex:27](../book/src/few-radius.tex#L27) | `prop` (`cu:q`) | Paper VIII | [few-radius.tex:27](08-inverse-problems/sections/few-radius.tex#L27) | `cu:q` | Compared |
| T139 | Ch.20 | [add20.tex:11](../book/src/add20.tex#L11) | `thm` (`add:waveformula`) | Paper VIII | [few-wave.tex:8](08-inverse-problems/sections/few-wave.tex#L8) | `p:wave` | Rechecked |
| T140 | Ch.21 | [prices.tex:9](../book/src/prices.tex#L9) | `thm` (`cp:main`) | Paper VIII | [02a-prices-main.tex:18](08-inverse-problems/sections/02a-prices-main.tex#L18) | `p:main` | Rechecked |
| T141 | Ch.21 | [prices.tex:70](../book/src/prices.tex#L70) | `prop` | Paper VIII | [prices-low.tex:33](08-inverse-problems/sections/prices-low.tex#L33) | `p:unique` | Compared |
| T142 | Ch.21 | [prices-waves.tex:5](../book/src/prices-waves.tex#L5) | `lem` (`cp:insert`) | Paper VIII | [prices-cert.tex:25](08-inverse-problems/sections/prices-cert.tex#L25) | `p:fold` | Rechecked |
| T143 | Ch.21 | [prices-compare.tex:19](../book/src/prices-compare.tex#L19) | `thm` | Paper VIII | [prices-compare.tex:27](08-inverse-problems/sections/prices-compare.tex#L27) | `p:improve` | Compared |
| T144 | Ch.22 | [cascade.tex:15](../book/src/cascade.tex#L15) | `thm` (`cca:unit`) | Paper VIII | [03-cascade-full.tex:27](08-inverse-problems/sections/03-cascade-full.tex#L27) | `ca:sensitivity` | Compared |
| T145 | Ch.22 | [cascade.tex:92](../book/src/cascade.tex#L92) | `lem` (`cca:extend`) | Paper VIII | [03-cascade-full.tex:194](08-inverse-problems/sections/03-cascade-full.tex#L194) | `ca:extend` | Compared |
| T146 | Ch.22 | [cascade.tex:124](../book/src/cascade.tex#L124) | `prop` (`cca:profiles`) | Paper VIII | [03-cascade-full.tex:421](08-inverse-problems/sections/03-cascade-full.tex#L421) | `ca:all` | Compared |
| T147 | Ch.22 | [cascade.tex:262](../book/src/cascade.tex#L262) | `prop` (`cca:expense`) | Paper VIII | [03-cascade-full.tex:263](08-inverse-problems/sections/03-cascade-full.tex#L263) | `ca:expense` | Compared |
| T148 | Ch.22 | [cascade.tex:284](../book/src/cascade.tex#L284) | `thm` (`cca:depth`) | Paper VIII | [03-cascade-full.tex:81](08-inverse-problems/sections/03-cascade-full.tex#L81) | `ca:order` | Compared |
| T149 | Ch.22 | [cascade.tex:323](../book/src/cascade.tex#L323) | `definition` | Paper VIII | [03-cascade-full.tex:553](08-inverse-problems/sections/03-cascade-full.tex#L553) | `ca:langs` | Definition |
| T150 | Ch.22 | [cascade.tex:343](../book/src/cascade.tex#L343) | `thm` (`cca:forest`) | Paper VIII | [03-cascade-full.tex:636](08-inverse-problems/sections/03-cascade-full.tex#L636) | `ca:decompose` | Rechecked |
| T151 | Ch.22 | [cascade.tex:371](../book/src/cascade.tex#L371) | `thm` (`cca:stock`) | Paper VIII | [03-cascade-full.tex:653](08-inverse-problems/sections/03-cascade-full.tex#L653) | `ca:prefixrule` | Compared |
| T152 | Ch.22 | [cascade.tex:401](../book/src/cascade.tex#L401) | `cor` | Paper VIII | [03-cascade-full.tex:771](08-inverse-problems/sections/03-cascade-full.tex#L771) | `ca:counter` | Compared |
| T153 | Ch.22 | [cascade.tex:416](../book/src/cascade.tex#L416) | `prop` (`cca:two`) | Paper VIII | [03-cascade-full.tex:690](08-inverse-problems/sections/03-cascade-full.tex#L690) | `ca:two` | Compared |
| T154 | Ch.22 | [cascade.tex:442](../book/src/cascade.tex#L442) | `thm` (`cca:opt`) | Paper VIII | [03-cascade-full.tex:904](08-inverse-problems/sections/03-cascade-full.tex#L904) | `ca:optimum` | Compared |
| T155 | Ch.22 | [cascade.tex:469](../book/src/cascade.tex#L469) | `thm` (`cca:inverse`) | Paper VIII | [03-cascade-full.tex:954](08-inverse-problems/sections/03-cascade-full.tex#L954) | `ca:reconstruct` | Rechecked |
| T156 | Ch.23 | [diagonal.tex:9](../book/src/diagonal.tex#L9) | `thm` (`cd:edge`) | Paper VIII | [04a-diagonal-main.tex:11](08-inverse-problems/sections/04a-diagonal-main.tex#L11) | `d:edge` | Rechecked |
| T157 | Ch.23 | [diagonal.tex:26](../book/src/diagonal.tex#L26) | `definition` | Paper VIII | [04a-diagonal-main.tex:31](08-inverse-problems/sections/04a-diagonal-main.tex#L31) | `d:costs` | Definition |
| T158 | Ch.23 | [diagonal.tex:34](../book/src/diagonal.tex#L34) | `thm` (`cd:floor`) | Paper VIII | [04a-diagonal-main.tex:40](08-inverse-problems/sections/04a-diagonal-main.tex#L40) | `d:unif` | Compared |
| T159 | Ch.23 | [diagonal.tex:70](../book/src/diagonal.tex#L70) | `prop` (`cd:all`) | Paper VIII | [diagonal-splice.tex:30](08-inverse-problems/sections/diagonal-splice.tex#L30) | `d:classify` | Compared |
| T160 | Ch.23 | [diagonal-cost.tex:3](../book/src/diagonal-cost.tex#L3) | `thm` (`cd:cost`) | Paper VIII | [04a-diagonal-main.tex:64](08-inverse-problems/sections/04a-diagonal-main.tex#L64) | `d:last` | Compared |
| T161 | Ch.23 | [diagonal-cost.tex:58](../book/src/diagonal-cost.tex#L58) | `cor` | Paper VIII | [diagonal-pieces.tex:37](08-inverse-problems/sections/diagonal-pieces.tex#L37) | `d:cor-limit` | Compared |
| T162 | Ch.24 | [prescribe.tex:12](../book/src/prescribe.tex#L12) | `thm` (`ca:budget`) | Paper VIII | [05a-prescribe-main.tex:18](08-inverse-problems/sections/05a-prescribe-main.tex#L18) | `a:budget` | Rechecked |
| T163 | Ch.24 | [prescribe.tex:25](../book/src/prescribe.tex#L25) | `thm` (`ca:result`) | Paper VIII | [05a-prescribe-main.tex:32](08-inverse-problems/sections/05a-prescribe-main.tex#L32) | `a:price` | Rechecked |
| T164 | Ch.24 | [prescribe.tex:36](../book/src/prescribe.tex#L36) | `thm` (`ca:geom`) | Paper VIII | [05a-prescribe-main.tex:43](08-inverse-problems/sections/05a-prescribe-main.tex#L43) | `a:geom` | Compared |
| T165 | Ch.24 | [prescribe-three.tex:24](../book/src/prescribe-three.tex#L24) | `cor` (`ca:3354`) | Paper VIII | [prescribe-pairs.tex:41](08-inverse-problems/sections/prescribe-pairs.tex#L41) | `a:twoall` | Compared |
| T166 | Ch.24 | [prescribe-three.tex:55](../book/src/prescribe-three.tex#L55) | `lem` (`ca:coarse`) | Paper VIII | [prescribe-main.tex:28](08-inverse-problems/sections/prescribe-main.tex#L28) | `a:coarse` | Compared |
| T167 | Ch.24 | [prescribe-boards.tex:5](../book/src/prescribe-boards.tex#L5) | `thm` (`ca:two`) | Paper VIII | [prescribe-two.tex:4](08-inverse-problems/sections/prescribe-two.tex#L4) | `a:boards` | Compared |
| T168 | Ch.25 | [tests.tex:16](../book/src/tests.tex#L16) | `definition` (`ct:valid`) | Paper VIII | [06a-tests-main.tex:24](08-inverse-problems/sections/06a-tests-main.tex#L24) | `et:def-valid` | Definition |
| T169 | Ch.25 | [tests.tex:27](../book/src/tests.tex#L27) | `thm` (`ct:main2`) | Paper VIII | [06a-tests-main.tex:53](08-inverse-problems/sections/06a-tests-main.tex#L53) | `et:main2` | Compared |
| T170 | Ch.25 | [tests.tex:36](../book/src/tests.tex#L36) | `thm` (`ct:main1`) | Paper VIII | [06a-tests-main.tex:66](08-inverse-problems/sections/06a-tests-main.tex#L66) | `et:main1` | Compared |
| T171 | Ch.25 | [tests-projection.tex:46](../book/src/tests-projection.tex#L46) | `lem` (`ct:finite`) | Paper VIII | [tests-projection.tex:70](08-inverse-problems/sections/tests-projection.tex#L70) | `et:finite` | Compared |
| T172 | Ch.25 | [tests-boards.tex:5](../book/src/tests-boards.tex#L5) | `lem` (`ct:plateau`) | Paper VIII | [tests-boards.tex:11](08-inverse-problems/sections/tests-boards.tex#L11) | `et:plateau` | Compared |
| T173 | Ch.26 | [scale.tex:13](../book/src/scale.tex#L13) | `thm` (`cs:adj`) | Paper VIII | [07a-scale-main.tex:20](08-inverse-problems/sections/07a-scale-main.tex#L20) | `s:turn` | Compared |
| T174 | Ch.26 | [scale.tex:29](../book/src/scale.tex#L29) | `thm` (`cs:card`) | Paper VIII | [07a-scale-main.tex:33](08-inverse-problems/sections/07a-scale-main.tex#L33) | `s:card` | Compared |
| T175 | Ch.26 | [scale.tex:101](../book/src/scale.tex#L101) | `lem` (`cs:ap`) | Paper VIII | [scale-pieces.tex:64](08-inverse-problems/sections/scale-pieces.tex#L64) | `s:form` | Compared |
| T176 | Ch.26 | [scale-columns.tex:5](../book/src/scale-columns.tex#L5) | `thm` (`cs:switch`) | Paper VIII | [07a-scale-main.tex:56](08-inverse-problems/sections/07a-scale-main.tex#L56) | `s:switch` | Compared |
| T177 | Ch.26 | [scale-columns.tex:33](../book/src/scale-columns.tex#L33) | `prop` (`cs:col`) | Paper VIII | [scale-switches.tex:21](08-inverse-problems/sections/scale-switches.tex#L21) | `s:col` | Compared |
| T178 | Ch.27 | [rank.tex:14](../book/src/rank.tex#L14) | `thm` (`rk:th`) | Paper III | [06a-rank-thresholds.tex:14](03-finite-templates/sections/06a-rank-thresholds.tex#L14) | `rk:th` | Compared |
| T179 | Ch.27 | [rank-seams.tex:37](../book/src/rank-seams.tex#L37) | `thm` (`rk:derivative`) | Paper III | [06b-rank-finite-seams.tex:37](03-finite-templates/sections/06b-rank-finite-seams.tex#L37) | `rk:derivative` | Rechecked |
| T180 | Ch.28 | [reconstruct.tex:38](../book/src/reconstruct.tex#L38) | `thm` (`crx:free`) | Paper V | [01a-reconstruct-main.tex:21](05-entropy-reconstruction/sections/01a-reconstruct-main.tex#L21) | `t:free` | Compared |
| T181 | Ch.28 | [reconstruct.tex:61](../book/src/reconstruct.tex#L61) | `thm` (`crx:all`) | Paper V | [01a-reconstruct-main.tex:37](05-entropy-reconstruction/sections/01a-reconstruct-main.tex#L37) | `t:all` | Compared |
| T182 | Ch.28 | [reconstruct-bridge.tex:19](../book/src/reconstruct-bridge.tex#L19) | `lem` (`crx:ends`) | Paper V | [reconstruct-bridge.tex:13](05-entropy-reconstruction/sections/reconstruct-bridge.tex#L13) | `l:ends` | Rechecked |
| T183 | Ch.28 | [reconstruct-count.tex:96](../book/src/reconstruct-count.tex#L96) | `lem` (`crx:mass`) | Paper V | [reconstruct-count.tex:66](05-entropy-reconstruction/sections/reconstruct-count.tex#L66) | `l:mass` | Compared |
| T184 | Ch.28 | [reconstruct-info.tex:5](../book/src/reconstruct-info.tex#L5) | `lem` (`crx:profiles`) | Paper V | [reconstruct-info.tex:5](05-entropy-reconstruction/sections/reconstruct-info.tex#L5) | `l:profiles` | Compared |
| T185 | Ch.29 | [sparse.tex:19](../book/src/sparse.tex#L19) | `thm` (`csp:main`) | Paper V | [02a-sparse-main.tex:24](05-entropy-reconstruction/sections/02a-sparse-main.tex#L24) | `sp:main` | Compared |
| T186 | Ch.29 | [sparse.tex:51](../book/src/sparse.tex#L51) | `thm` (`csp:more`) | Paper V | [02a-sparse-main.tex:45](05-entropy-reconstruction/sections/02a-sparse-main.tex#L45) | `sp:more` | Compared |
| T187 | Ch.29 | [sparse-geometry.tex:52](../book/src/sparse-geometry.tex#L52) | `lem` (`csp:real`) | Paper V | [sparse-geometry.tex:36](05-entropy-reconstruction/sections/sparse-geometry.tex#L36) | `sp:real` | Compared |
| T188 | Ch.29 | [sparse-order.tex:7](../book/src/sparse-order.tex#L7) | `lem` (`csp:deck`) | Paper V | [sparse-order.tex:5](05-entropy-reconstruction/sections/sparse-order.tex#L5) | `sp:deck` | Compared |
| T189 | Ch.29 | [sparse-order.tex:30](../book/src/sparse-order.tex#L30) | `prop` (`csp:million`) | Paper V | [sparse-order.tex:21](05-entropy-reconstruction/sections/sparse-order.tex#L21) | `sp:million` | Compared |
| T190 | Ch.30 | [area.tex:7](../book/src/area.tex#L7) | `thm` (`ar:pack`) | Paper VI | [01a-area-pack.tex:7](06-spatial-growth/sections/01a-area-pack.tex#L7) | `p6:ar:pack` | Compared |
| T191 | Ch.30 | [area-square.tex:3](../book/src/area-square.tex#L3) | `thm` (`ar:sq`) | Paper VI | [01b-area-growth-square.tex:3](06-spatial-growth/sections/01b-area-growth-square.tex#L3) | `p6:ar:sq` | Compared |
| T192 | Ch.30 | [area-growth.tex:5](../book/src/area-growth.tex#L5) | `thm` (`ar:growth`) | Paper VI | [01b-area-growth-square.tex:136](06-spatial-growth/sections/01b-area-growth-square.tex#L136) | `p6:ar:growth` | Compared |
| T193 | Ch.31 | [front.tex:38](../book/src/front.tex#L38) | `thm` (`cf:time`) | Paper VI | [02a-front-main.tex:39](06-spatial-growth/sections/02a-front-main.tex#L39) | `thm:front-time` | Compared |
| T194 | Ch.31 | [front.tex:68](../book/src/front.tex#L68) | `thm` (`cf:defect`) | Paper VI | [02a-front-main.tex:64](06-spatial-growth/sections/02a-front-main.tex#L64) | `thm:front-law` | Compared |
| T195 | Ch.31 | [front.tex:102](../book/src/front.tex#L102) | `thm` (`cf:triangle`) | Paper VI | [02a-front-main.tex:99](06-spatial-growth/sections/02a-front-main.tex#L99) | `thm:front-simplex` | Compared |
| T196 | Ch.31 | [front-height.tex:24](../book/src/front-height.tex#L24) | `prop` (`cf:record`) | Paper VI | [front-height.tex:19](06-spatial-growth/sections/front-height.tex#L19) | `prop:front-height` | Compared |
| T197 | Ch.31 | [front-height.tex:39](../book/src/front-height.tex#L39) | `lem` (`cf:wall`) | Paper VI | [front-height.tex:64](06-spatial-growth/sections/front-height.tex#L64) | `lem:front-wall` | Compared |
| T198 | Ch.31 | [front-height.tex:47](../book/src/front-height.tex#L47) | `lem` (`cf:edge`) | Paper VI | [front-height.tex:77](06-spatial-growth/sections/front-height.tex#L77) | `lem:front-hard` | Compared |
| T199 | Ch.31 | [front-cuts.tex:5](../book/src/front-cuts.tex#L5) | `lem` (`cf:local`) | Paper VI | [front-localtime.tex:8](06-spatial-growth/sections/front-localtime.tex#L8) | `lem:front-one` | Compared |
| T200 | Ch.31 | [front-cuts.tex:54](../book/src/front-cuts.tex#L54) | `lem` (`cf:class`) | Paper VI | [front-cuts.tex:12](06-spatial-growth/sections/front-cuts.tex#L12) | `lem:front-cuts` | Compared |
| T201 | Ch.31 | [front-pass.tex:11](../book/src/front-pass.tex#L11) | `prop` (`cf:pass`) | Paper VI | [front-pass.tex:10](06-spatial-growth/sections/front-pass.tex#L10) | `prop:front-pass` | Compared |
| T202 | Ch.32 | [front-count.tex:27](../book/src/front-count.tex#L27) | `thm` (`cf:exact`) | Paper V | [03a-front-count-main.tex:39](05-entropy-reconstruction/sections/03a-front-count-main.tex#L39) | `thm:front-exact` | Compared |
| T203 | Ch.32 | [front-count.tex:35](../book/src/front-count.tex#L35) | `thm` (`cf:reveal`) | Paper V | [03a-front-count-main.tex:48](05-entropy-reconstruction/sections/03a-front-count-main.tex#L48) | `thm:front-reveal` | Compared |
| T204 | Ch.32 | [front-count.tex:57](../book/src/front-count.tex#L57) | `thm` (`cf:small`) | Paper V | [03a-front-count-main.tex:78](05-entropy-reconstruction/sections/03a-front-count-main.tex#L78) | `thm:front-compact` | Compared |
| T205 | Ch.32 | [front-count.tex:76](../book/src/front-count.tex#L76) | `lem` (`cf:lag`) | Paper V | [front-model.tex:88](05-entropy-reconstruction/sections/front-model.tex#L88) | `lem:front-lag` | Compared |
| T206 | Ch.32 | [front-clusters.tex:13](../book/src/front-clusters.tex#L13) | `lem` (`cf:cluster`) | Paper V | [front-clusters.tex:26](05-entropy-reconstruction/sections/front-clusters.tex#L26) | `lem:front-cluster` | Compared |
| T207 | Ch.32 | [front-square.tex:12](../book/src/front-square.tex#L12) | `prop` (`cf:switch`) | Paper V | [front-inserts.tex:18](05-entropy-reconstruction/sections/front-inserts.tex#L18) | `prop:front-switch` | Rechecked |
| T208 | Ch.32 | [front-square.tex:137](../book/src/front-square.tex#L137) | `cor` (`cf:entryonly`) | Paper V | [front-compact.tex:85](05-entropy-reconstruction/sections/front-compact.tex#L85) | `cor:front-entry` | Rechecked |
| T209 | Ch.32 | [front-square.tex:148](../book/src/front-square.tex#L148) | `cor` (`cf:massonly`) | Paper V | [front-compact.tex:104](05-entropy-reconstruction/sections/front-compact.tex#L104) | `cor:front-mass` | Compared |
| T210 | Ch.33 | [turns.tex:11](../book/src/turns.tex#L11) | `thm` (`tu:main`) | Paper V | [04a-turns-main.tex:23](05-entropy-reconstruction/sections/04a-turns-main.tex#L23) | `tu:main` | Rechecked |
| T211 | Ch.33 | [turns.tex:23](../book/src/turns.tex#L23) | `cor` (`tu:prices`) | Paper V | [04a-turns-main.tex:35](05-entropy-reconstruction/sections/04a-turns-main.tex#L35) | `tu:prices` | Compared |
| T212 | Ch.33 | [turns.tex:81](../book/src/turns.tex#L81) | `lem` (`tu:lap`) | Paper V | [turns-cycle.tex:34](05-entropy-reconstruction/sections/turns-cycle.tex#L34) | `tu:lap` | Compared |
| T213 | Ch.33 | [turns-plan.tex:69](../book/src/turns-plan.tex#L69) | `lem` (`tu:seed`) | Paper V | [turns-plan.tex:69](05-entropy-reconstruction/sections/turns-plan.tex#L69) | `tu:seed` | Compared |
| T214 | Ch.33 | [turns-limit.tex:9](../book/src/turns-limit.tex#L9) | `thm` (`tu:profile`) | Paper V | [turns-limit.tex:9](05-entropy-reconstruction/sections/turns-limit.tex#L9) | `tu:profile` | Compared |
| T215 | Ch.34 | [link.tex:7](../book/src/link.tex#L7) | `thm` (`lk:main`) | Paper V | [05a-link-main.tex:5](05-entropy-reconstruction/sections/05a-link-main.tex#L5) | `p5:lk:main` | Compared |
| T216 | Ch.34 | [link.tex:62](../book/src/link.tex#L62) | `lem` (`lk:cycle`) | Paper V | [05a-link-main.tex:61](05-entropy-reconstruction/sections/05a-link-main.tex#L61) | `p5:lk:cycle` | Compared |
| T217 | Ch.34 | [link-words.tex:3](../book/src/link-words.tex#L3) | `cor` (`lk:deck`) | Paper V | [05b-link-plan-words.tex:144](05-entropy-reconstruction/sections/05b-link-plan-words.tex#L144) | `p5:lk:deck` | Compared |
| T218 | Ch.34 | [add34.tex:5](../book/src/add34.tex#L5) | `thm` (`add:quadformula`) | Paper V | [05c-add34-quadratic.tex:5](05-entropy-reconstruction/sections/05c-add34-quadratic.tex#L5) | `p5:quadformula` | Compared |
| T219 | Ch.35 | [wakes.tex:11](../book/src/wakes.tex#L11) | `thm` (`wa:three`) | Paper VI | [03a-wakes-cross-narrow.tex:11](06-spatial-growth/sections/03a-wakes-cross-narrow.tex#L11) | `p6:wa:three` | Rechecked |
| T220 | Ch.35 | [wakes-narrow.tex:24](../book/src/wakes-narrow.tex#L24) | `thm` (`wa:width`) | Paper VI | [03a-wakes-cross-narrow.tex:89](06-spatial-growth/sections/03a-wakes-cross-narrow.tex#L89) | `p6:wa:width` | Compared |
| T221 | Ch.35 | [wakes-record.tex:5](../book/src/wakes-record.tex#L5) | `prop` (`wa:lag`) | Paper VI | [03b-wakes-record.tex:5](06-spatial-growth/sections/03b-wakes-record.tex#L5) | `p6:wa:lag` | Compared |
| T222 | Ch.35 | [add35.tex:9](../book/src/add35.tex#L9) | `thm` (`add:firstexception`) | Paper VI | [03c-add35-firstexception.tex:9](06-spatial-growth/sections/03c-add35-firstexception.tex#L9) | `p6:firstexc` | Compared |
| T223 | Ch.36 | [escape.tex:12](../book/src/escape.tex#L12) | `thm` (`ce:main`) | Paper I | [01-intro.tex:5](01-escape-times/sections/01-intro.tex#L5) | `ee:residence` | Compared |
| T224 | Ch.36 | [escape.tex:92](../book/src/escape.tex#L92) | `thm` (`ce:fixed`) | Paper I | [01-intro.tex:45](01-escape-times/sections/01-intro.tex#L45) | `ee:optimal` | Compared |
| T225 | Ch.36 | [escape-strip.tex:7](../book/src/escape-strip.tex#L7) | `lem` (`ce:return`) | Paper I | [02-rect.tex:44](01-escape-times/sections/02-rect.tex#L44) | `ee:return` | Rechecked |
| T226 | Ch.36 | [escape-hand.tex:97](../book/src/escape-hand.tex#L97) | `lem` (`ce:12`) | Paper I | [A02-sharp.tex:28](01-escape-times/sections/A02-sharp.tex#L28) | `ee:twelve` | Rechecked |
| T227 | Ch.36 | [escape-profile.tex:14](../book/src/escape-profile.tex#L14) | `thm` (`ce:irrational`) | Paper I | [05-profile.tex:17](01-escape-times/sections/05-profile.tex#L17) | `ee:irrational` | Rechecked |
| T228 | Ch.36 | [escape-arms.tex:35](../book/src/escape-arms.tex#L35) | `lem` (`ce:completion`) | Paper I | [06-field.tex:194](01-escape-times/sections/06-field.tex#L194) | `ee:completion` | Compared |
| T229 | Ch.36 | [escape-more.tex:24](../book/src/escape-more.tex#L24) | `prop` (`ce:eventhm`) | Paper I | [A03-even.tex:23](01-escape-times/sections/A03-even.tex#L23) | `ee:eventhm` | Compared |
| T230 | Ch.36 | [escape-more.tex:121](../book/src/escape-more.tex#L121) | `thm` (`ce:oddrate`) | Paper I | [07-depend.tex:31](01-escape-times/sections/07-depend.tex#L31) | `ee:odd` | Rechecked |
| T231 | App.D | [addD.tex:14](../book/src/addD.tex#L14) | `prop` (`add:over`) | Paper VII | [05c-addD-per-window.tex:24](07-translation-classification/sections/05c-addD-per-window.tex#L24) | `p7:add-over` | Compared |
| T232 | App.D | [addD.tex:55](../book/src/addD.tex#L55) | `thm` (`add:under`) | Paper VII | [05c-addD-per-window.tex:88](07-translation-classification/sections/05c-addD-per-window.tex#L88) | `p7:add-under` | Compared |
| T233 | App.D | [addD.tex:247](../book/src/addD.tex#L247) | `prop` (`add:equality`) | Paper VII | [05c-addD-per-window.tex:386](07-translation-classification/sections/05c-addD-per-window.tex#L386) | `p7:add-equality` | Compared |

## Chapters and appendices without numbered statements

| Source | Material | English destination |
|---|---|---|
| [Ch. 1](../book/src/intro.tex) | Seven-cell example and introduction | [VII, example](07-translation-classification/sections/01-core-translation.tex) and [model](07-translation-classification/sections/01b-model-add3.tex) |
| [Ch. 37](../book/src/verification.tex) | Computation and independent replay | [Handbook, §2](09-verification-handbook/sections/02-computation-replay.tex) |
| [Ch. 38](../book/src/audit-new.tex) | Proof dependencies and revisions | [Handbook, §3](09-verification-handbook/sections/03-audit-axioms.tex) |
| [Ch. 39](../book/src/conclusion.tex) | Conclusions and open questions | [Handbook, §4](09-verification-handbook/sections/04-conclusions-open.tex) |
| [App. A](../book/src/appendices.tex) | Five-bit check and replay examples | [Handbook, Appendix A](09-verification-handbook/sections/05-appA-fivebit.tex) |
| [App. B](../book/src/appendices.tex) | Short-window parameters | [Handbook, Appendix B](09-verification-handbook/sections/06-appB-params.tex) |
| [App. C](../book/src/reproduce.tex) | Verification commands | [Handbook, Appendix C](09-verification-handbook/sections/07-appC-reproduce.tex) |
| [App. E](../book/src/addE.tex) | Three worked examples | [Handbook, Appendix E](09-verification-handbook/sections/08-appE-examples.tex) |

Appendix D has numbered propositions and appears in the concordance under Paper VII. Use [check.py](check.py) to recheck source locations and inclusion, local links, bibliography records, figure references, Appendix B and the build manifest.
