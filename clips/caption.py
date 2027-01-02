"""Put meme text on an AI clip. python3 clips/caption.py in.mp4 out.mp4 "COWBOYS FANS" "EVERY SINGLE YEAR" '[[0,4.3,"\\"THIS IS OUR YEAR\\""],[4.3,99,"\\"OK... NEXT YEAR\\""]]'
For the "average fan" format pass "THE AVERAGE" "EAGLES FAN": the second line is then the huge one.
Top two lines stay up the whole time (say WHICH fan in line 1). The JSON lines are [start,end,text] at the bottom.
Optional 6th argument: y positions [line1,line2,bottom], e.g. "[1010,1125,1390]" to put text on the shirt when a head or hat fills the top.
A bottom line may carry its own y as a 4th item: [4.3,99,"NO TABLE IS SAFE",520].
If hands or head get cut off at the top of the AI clip, put a team-colour bar above it first (see clip_bills_average in clips/README.md)."""
import sys,json,subprocess,os,tempfile
from PIL import Image,ImageDraw,ImageFont
F=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','fonts','Anton-Regular.ttf')
src,out,a,b,l=sys.argv[1:6]; d=tempfile.mkdtemp()
def lay(items,name):
    im=Image.new('RGBA',(1080,1920)); dr=ImageDraw.Draw(im)
    for s,size,y in items:
        while ImageFont.truetype(F,size).getlength(s)>980: size-=4
        dr.text((540,y),s,font=ImageFont.truetype(F,size),anchor='mm',fill='white',stroke_width=max(8,size//13),stroke_fill='black')
    im.save(f'{d}/{name}.png')
Y=json.loads(sys.argv[6]) if len(sys.argv)>6 else [170,278,1536]
avg=a.upper().startswith('THE AVERAGE')  # team name is the big line in this format
lay([(a,92 if avg else 150,Y[0]),(b,170 if avg else 84,Y[1])],'top'); L=json.loads(l)
for i,x in enumerate(L): lay([(x[2],104,x[3] if len(x)>3 else Y[2])],f'l{i}')
cmd=['ffmpeg','-nostdin','-v','error','-y','-i',src,'-i',f'{d}/top.png']
for i in range(len(L)): cmd+=['-i',f'{d}/l{i}.png']
fc='[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920[v];[v][1:v]overlay[o0]'
for i,x in enumerate(L): fc+=f";[o{i}][{i+2}:v]overlay=enable='between(t,{x[0]},{x[1]})'[o{i+1}]"
subprocess.run(cmd+['-filter_complex',fc,'-map',f'[o{len(L)}]','-map','0:a?','-c:v','libx264','-crf','17','-pix_fmt','yuv420p','-af','loudnorm=I=-14:TP=-1.5','-ar','44100','-c:a','aac','-b:a','192k','-movflags','+faststart',out],check=True)
