import zipfile, json, sys

zf = zipfile.ZipFile(sys.argv[1])
print('Files:')
for n in zf.namelist():
    print(f'  {n}')

m = json.loads(zf.read('manifest.json'))
print('\nAnalyses:')
for a in m.get('analyses', []):
    print(f"  id={a.get('original_id')}, windows={a.get('has_windows')}")
