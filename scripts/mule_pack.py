import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "server"))
import mule
man = mule.build_bundle()
print("bundle ready:", len(man["files"]), "files,", sum(len(f["chunks"]) for f in man["files"]), "chunks (content-addressed, dedup)")
