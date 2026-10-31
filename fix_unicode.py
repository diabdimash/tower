# import os

# # Fix each line specifically
# fixes = {
#     'app/check_indexes.py': [
#         ('📁', '[DIR]'),
#         ('❌', '[ERROR]'),
#     ],
#     'app/services/fatigue/crack_growth_calculator.py': [
#         ('MPa√m', 'MPa*sqrt(m)'),
#         ('est_Lr≈', 'est_Lr~'),
#     ],
#     'app/services/pipeline_analysis/local_analysis.py': [
#         ('.1f}°\")', '.1f}deg\")'),
#     ],
# }

# for path, replacements in fixes.items():
#     path = path.replace('/', os.sep)
#     content = open(path, 'r', encoding='utf-8').read()
#     changed = False
#     for old, new in replacements:
#         if old in content:
#             content = content.replace(old, new)
#             changed = True
#             print(f'Fixed: {path}  {repr(old)} -> {new}')
#     if changed:
#         open(path, 'w', encoding='utf-8').write(content)

# print('Done')




import zipfile, json, sys

zf = zipfile.ZipFile(sys.argv[1])
print('Files:')
for n in zf.namelist():
    print(f'  {n}')

m = json.loads(zf.read('manifest.json'))
print('\nAnalyses:')
for a in m.get('analyses', []):
    print(f"  id={a.get('original_id')}, windows={a.get('has_windows')}")