# Identity hybrid 17 — learned real-image evidence association
2026-12-09. Reference review and actual executable comparative experiment, not a product integration. Preregistration c5a7ebf61f4799c4a56aa0356b372b1d5b21c8e6. Splink/Fellegi–Sunter term frequency, DeepSORT appearance+association and selective risk motivate the design; no exact implementation or superiority claim for these references. All arms use identical exact 13-way partial injective assignment with abstention. Train logistic pair scorers on dev, select threshold and margin on validation <=1% conditional error, then evaluate test. The classical weighted arm discounts IDs shared across history; hybrid learns six inputs from ID overlap, rarity, DCT, visual histogram and actual existing MobileNet similarities. No simulated neural features; reuse saved inference outputs, no new inference.

51 actual previously inspected catalogue images, 11 proxy families separated 4/3/4 across dev/val/test. 720 constructed revision episodes per split, 6 regimes. 4,320 labelled pair features per training arm, 500 full batch gradient steps. 840 validation grid rows. Test 720 episodes, 1,440 true carryovers; not 1,440 independent photos/trips. Source group labels not actual user intent. No fresh holdout or original TripIdentity rerun. Result commit 90374a74cccf3496096f07766410781997c58683; episode predictions a4088d397650d08a584ff529bf90744b781c44f9.

| Arm | Validation correct/wrong | Test correct/wrong | Test conditional error | Test recall |
|---|---:|---:|---:|---:|
| jaccard | 0/0 | 0/0 | — | 0.00% |
| weighted | 0/0 | 0/0 | — | 0.00% |
| visual | 1431/9 | 1434/3 | 0.2088% | 99.58% |
| mobile | 1428/12 | 1437/3 | 0.2083% | 99.79% |
| equal_fusion | 1406/11 | 1417/6 | 0.4216% | 98.40% |
| learned_classical | 1415/11 | 1431/3 | 0.2092% | 99.38% |
| learned_neural | 1428/12 | 1437/3 | 0.2083% | 99.79% |
| hybrid | 1430/10 | 1439/1 | 0.0694% | 99.93% |

Hybrid 1/1440 wrong (0.0694%), neural 3/1440 (0.2083%); paired episodes 3 hybrid better, 1 neural better, 716 tied. Validation hybrid 10/1440 wrong (0.6944%), vs neural 12/1440. Combined stress hybrid and neural both 239 correct, 1 wrong; 240/240 correct in disjoint-view constructed cases. Simple equal fusion worsens results, identity-only arms have no feasible nonempty validation configuration at <=1%. No statistical generalization: four test families, repeated and previously inspected photographs, only two existing groups and a new group per episode, no semantic/natural trip truth, no hard same-place different-event controls. Hybrid improvement is promising but small and not proof of global superiority; 0.5% regular / 1% stress long-term targets cannot be accepted from this study. Rights and native cost remain open.

Independent saved-decision recount at 77602f1372f93d239ffae3cd90241cdc72f68303: 5,760 episode-arm checks, 17,280 decisions, 840 calibration rows; split and injectivity checked. Recount not fresh predictor or model rerun. Reproduce by loading pinned source results.json and experiment.js and invoking experiment(source). Model weights, search grids and outcomes retained in results.json; episode truth/decisions in test-replay.json. Next: new independently annotated natural photo/event families and hard look-alikes; compare exact unchanged TripIdentity on same inputs, multiple modern local AI embeddings, learned/robust classical baselines and hybrid ablations under recall/risk/resource constraints. User-authority exclusions remain hard gates. No numbered checkpoint, new media or external inference count, product change, paid action or CI.
