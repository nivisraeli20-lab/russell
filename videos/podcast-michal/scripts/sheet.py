import sys,subprocess,importlib
n=sys.argv[1];C=importlib.import_module("cap"+n).CAPS;E=[c[0] for c in C[1:]]+[99]
for part in(0,1):
    ks=[int((c[0]+min(.4,(e-c[0])*.7))*25)+3 for c,e in zip(C,E)][part*len(C)//2:(part+1)*len(C)//2]
    sel="+".join(f"eq(n,{k})" for k in ks)
    subprocess.run(["ffmpeg","-v","error","-y","-i",f"out/reel-{n}-captions.mp4","-vf",f"select='{sel}',crop=1080:900:0:560,scale=300:-1,tile=8x5","-fps_mode","vfr","-frames:v","1",f"cap/q{n}{part}.jpg"],check=True)
