# My documentation notes (Person 1)

## AI/ML Model Details
- Algorithms compared: Logistic Regression and Random Forest
- Best model kept: (fill in from the Scoring page)
- Accuracy: Logistic Regression = ___%, Random Forest = ___%
- Features: source, budget, company size, website minutes, emails opened
- Label: converted (0 or 1)
- Split: 80% training, 20% testing
- Explainability: permutation feature importance chart
- Output: probability turned into a score 0-100, then Hot (70+), Warm (40-69), Cold (below 40)

## Dataset Information
- Type: synthetic, generated in core/scoring.py
- Size: 1,500 rows (1,200 train, 300 test)
- Why synthetic: no real business lead data was available
- Limitation: accuracy shows the pipeline works, not real-world performance

## Challenges I faced
- Git: merge conflict and rejected push, fixed by pulling with --allow-unrelated-histories
- Typo in file name (dp.py instead of db.py) caused an ImportError
- OneDrive folder gave "permission denied" when creating venv
- (add more as they happen)

## Future enhancements
- Train on real CRM data
- Retrain the model automatically as leads convert
- Connect email and WhatsApp for real sending