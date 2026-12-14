import sys,re
src=open('/var/tmp/claude-1000/stickers/cand/hooks/sprite/stickers.ts').read()
for n in sys.argv[1:]:
    m=re.search(r'export const S%02d: Loop<Art> = \[(.*?)\n\]'%int(n),src,re.S)
    fr=[re.findall(r"'([^']*)'",f) for f in m.group(1).split('pic(')[1:]]
    print('#',n,len(fr),'frames')
    for k in range(0,len(fr),4):
        chunk=fr[k:k+4]
        for r in range(14): print('  '.join(f[r] for f in chunk))
        print()
