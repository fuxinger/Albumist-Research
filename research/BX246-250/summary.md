# Key metrics (derived, rounded)
First study: 36 dev and 96 test simulated profiles, 55 settings, 672 test rows.
| Method | Known exposure NDCG@10 | Hidden context | Drift |
|---|---:|---:|---:|
| Generic | .6125 | .6098 | .6215 |
| Unseen as negative | .8079 | .7858 | .4780 |
| Seen only | .9444 | .8965 | .3194 |
| Observable IPS | .9419 | .8876 | .3441 |
| Oracle IPS | .9419 | .8936 | .3441 |
| Explicit only | .8603 | .8188 | .3555 |
| Hybrid | .9477 | .9031 | .3351 |
Unexposed simulated binary relevance .4709/.3994/.4705. Average exposure 92.22/99.94/93.34 of 240; hybrid extra 24 explicit labels, no cost-matched comparison. Paired bootstrap hybrid vs seen descriptive ranges include zero stable/hidden.
Second study 72 new simulated profiles; 8 and 24 separate support labels; 720 rows. NDCG@10 with 24 recent ratings:
| Method | Stable | Hidden | Drift |
|---|---:|---:|---:|
| Generic | .6212 | .6292 | .6640 |
| Old | .9571 | .8903 | .2630 |
| Fresh only | .8811 | .8490 | .8788 |
| Fixed mix | .9563 | .9108 | .4421 |
| Adaptive | .9423 | .8566 | .8536 |
Adaptive 8 labels: .9229/.8059/.6875. Fresh 8: .7452/.7020/.7825. Strong drift intentionally constructed; no user burden or real preference inference. All learned historical arms lost to generic on first shift test; fresh feedback helps but adaptive is not best. No model selected.
Independent verifier PASS 1392 rows, disjoint evaluated seeds, NDCG/recall/utility and aggregate cells recomputed. SHA256 results.json 4a8444dd2a138415fcec0b42bb444020ab60d8f8c55bb2303acd1877e413113b; iteration2.json 21f44b7a6b06c3815ab3bd9f54c904f5535728f7f426b6948020190e80f59063.
