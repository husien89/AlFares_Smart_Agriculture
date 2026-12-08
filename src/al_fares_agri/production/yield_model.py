cd /opt/alfaris/repo

echo "===== YIELD MODEL ====="
cat src/al_fares_agri/production/yield_model.py

echo "===== PRODUCTION INIT ====="
cat src/al_fares_agri/production/__init__.py

echo "===== PRODUCTION TESTS ====="
grep -R -n -E "estimate_yield|yield_model|production" tests
