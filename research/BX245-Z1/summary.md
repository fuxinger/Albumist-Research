# Results (derived concise table)
72 original pairs, 288 shifted repeats. Correct = context-distorted preferred over designated detail-distorted, not aesthetic preference. All ties 0.
| Method | Original /72 | Shifted /288 |
|---|---:|---:|
| Laplacian |59|236|
| Tenengrad |60|240|
| Smoothed gradient |57|228|
| Candidate saliency gradient |30|172|
| Global SSIM |28|112|
| Center SSIM |67|193|
| Saliency SSIM |66|251|
| Privileged ROI SSIM |72|288|
FR SSIM needs known clean reference. Focal RMSE higher 23/24 blur, 12/24 noise, 9/24 exposure. No independent new families. 504 crop candidates/24 cases.
| Crop selector | Mean target area | Worst target area | At best feasible /24 |
|---|---:|---:|---:|
| Center | .8284 | .4157 | 16 |
| Gradient | .7149 | 0 | 11 |
| Saliency | .8168 | 0 | 12 |
| Thirds | .8077 | .0803 | 13 |
9/24 exact geometric full-target infeasible; contain mean destination fill .5949. Independent calculations PASS 2880 metric comparisons and continuous feasibility. Raw data SHA256 results.json c61ed7cab56f1a614bfb21e702c8ef2430ca568fc0ea270cc70152f16ee58b3c; stress.json 6138da1001159a121b94f51e2348a4c5a4689f150e24ae9fcdbfeaf494efcbb1. See external delta for full scores and input hashes.
