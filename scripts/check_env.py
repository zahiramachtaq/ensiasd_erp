import os
for k, v in os.environ.items():
    if 'github' in k.lower() or 'token' in k.lower() or 'gh_' in k.lower():
        print(k, '=', v)
print("done")
