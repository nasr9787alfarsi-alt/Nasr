"""Side-by-side film: original test version (left) and revised version (right), with the revised sound. usage: compare2.py ORIGINAL.mp4 REVISED.mp4 OUT.mp4"""
import sys,subprocess
a,b,o=sys.argv[1:]; f="DejaVu-Sans-Bold"
subprocess.run(["convert","-size","1280x1200","xc:none","-font",f,"-pointsize","30","-fill","white","-gravity","NorthWest","-annotate","+225+18","ORIGINAL","-annotate","+880+18","REVISED","/tmp/cmp-label.png"],check=True)
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",a,"-i",b,"-i","/tmp/cmp-label.png","-filter_complex","[0:v]scale=600:1066[x];[1:v]scale=600:1066[y];color=c=0x01203F:s=1280x1200:r=24:d=30[k];[k][x]overlay=26:80[p];[p][y]overlay=654:80[q];[q][2:v]overlay[v]","-map","[v]","-map","1:a","-t","30","-c:v","libx264","-crf","20","-preset","medium","-pix_fmt","yuv420p","-c:a","copy","-movflags","+faststart",o],check=True)
