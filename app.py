import streamlit as st, random, tempfile, os, textwrap
from PIL import Image, ImageDraw, ImageFont

st.set_page_config(page_title='Instagram Joke Reel Generator', page_icon='🎬')
st.title('🎬 Instagram Joke Meme Reel Generator')
st.caption('Create vertical 9:16 joke reels with animated text, backgrounds, optional music and export.')

samples={
'English':['Me: I will sleep early tonight. Also me at 2 AM: researching whether penguins have knees.','My bank account and I are in a long-distance relationship. It avoids me.','I need six months of vacation, twice a year.','The Wi-Fi went down. I had to talk to my family. They seem nice.'],
'Hindi':['मैंने सोचा आज जल्दी सोऊँगा… फिर मोबाइल ने कहा: एक वीडियो और!','पैसे इतने तेज़ी से गायब होते हैं कि बैंक भी पूछता है: सब ठीक है?','काम करने बैठा था… चाय ने मीटिंग बुला ली।','जिम जाने का प्लान रोज़ बनता है, बस जिम को पता नहीं।'],
'Hinglish':['Kal se diet pakka… aaj bas farewell party hai.','Laptop hang hua, maine bhi emotional support mein hang hona chaha.','Productivity ka plan banaya… plan hi productive nikla.']}

def font(sz):
    for f in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','C:/Windows/Fonts/arialbd.ttf']:
        try: return ImageFont.truetype(f,sz)
        except: pass
    return ImageFont.load_default()

def make_frame(text, bg, style, t, duration, custom=None):
    W,H=1080,1920
    if custom:
        im=Image.open(custom).convert('RGB').resize((W,H))
    else:
        palettes={'Neon':[(18,8,45),(60,12,110)],'Sunset':[(255,120,60),(120,40,120)],'Ocean':[(0,90,130),(15,20,80)],'Mint':[(0,120,95),(30,35,65)]}
        c1,c2=palettes[bg]
        im=Image.new('RGB',(W,H)); pix=im.load()
        for y in range(H):
            a=y/(H-1)
            for x in range(W):
                b=x/(W-1)*.12+a*.88
                pix[x,y]=tuple(int(c1[i]*(1-b)+c2[i]*b) for i in range(3))
    d=ImageDraw.Draw(im)
    # Animated accent elements
    for k in range(14):
        x=(k*83+int(t*130))%W; y=(k*137+int(t*95))%H
        d.ellipse((x-5,y-5,x+5,y+5),fill=(255,255,255))
    d.rounded_rectangle((90,210,990,1710),radius=55,outline=(255,255,255),width=6)
    chunks=textwrap.wrap(text,32)
    f=font(88 if len(chunks)<5 else 70)
    block='\n'.join(chunks)
    bb=d.multiline_textbbox((0,0),block,font=f,spacing=30,align='center',stroke_width=4)
    tw,th=bb[2]-bb[0],bb[3]-bb[1]
    y=(H-th)//2
    d.multiline_text(((W-tw)//2,y),block,font=f,fill='white',spacing=30,align='center',stroke_width=5,stroke_fill='black')
    d.text((W//2,1580),'😂  FOLLOW FOR MORE  😂',font=font(45),anchor='mm',fill='white',stroke_width=2,stroke_fill='black')
    return im

lang=st.selectbox('Joke language',['English','Hindi','Hinglish'])
mode=st.radio('Content',['Random sample','Write my own joke','Generate using Ollama'],horizontal=True)
if mode=='Random sample': joke=st.selectbox('Choose joke',samples[lang])
elif mode=='Write my own joke': joke=st.text_area('Joke / meme text',height=120,placeholder='Type your joke here…')
else:
    joke=st.text_area('Optional topic',placeholder='e.g. office life, exams, technology')
    if st.button('Generate joke with Ollama'):
        try:
            import requests
            model=st.text_input('Ollama model name',value='llama3.2')
            r=requests.post('http://localhost:11434/api/generate',json={'model':model,'prompt':f'Write one funny Instagram reel joke in {lang} about {joke}. Keep it concise.','stream':False},timeout=120)
            st.session_state['generated']=r.json().get('response','')
        except Exception as e: st.error('Ollama request failed. Is Ollama running? '+str(e))
    joke=st.session_state.get('generated',joke)

bg=st.selectbox('Background theme',['Neon','Sunset','Ocean','Mint'])
upload=st.file_uploader('Optional background image (portrait preferred)',type=['png','jpg','jpeg'])
style=st.selectbox('Animation style',['Moving sparkle accents','Text reveal (sequence)','Static text'])
duration=st.slider('Reel duration (seconds)',5,30,12)
caption=st.text_input('Caption','😂 Tag someone who does this!')
hashtags=st.text_input('Hashtags','#jokes #memes #reels #funny #comedy')
if joke and st.button('Create Reel MP4',type='primary'):
    try:
        from moviepy import ImageClip, concatenate_videoclips, AudioFileClip
    except ImportError:
        try: from moviepy.editor import ImageClip, concatenate_videoclips, AudioFileClip
        except: st.error('MoviePy missing. Install dependencies via run.bat.'); st.stop()
    tmp=tempfile.mkdtemp(); clips=[]
    steps=5 if style=='Text reveal (sequence)' else 1
    for i in range(steps):
        shown=joke if steps==1 else joke[:max(1,int(len(joke)*(i+1)/steps))]
        im=make_frame(shown,bg,style,i*duration/steps,duration,upload)
        p=os.path.join(tmp,f'frame{i}.png'); im.save(p)
        clip=ImageClip(p)
        if hasattr(clip,'with_duration'): clip=clip.with_duration(duration/steps)
        else: clip=clip.set_duration(duration/steps)
        clips.append(clip)
    video=concatenate_videoclips(clips,method='compose')
    out=os.path.join(tmp,'instagram_reel.mp4')
    video.write_videofile(out,fps=24,codec='libx264',audio=False,logger=None)
    with open(out,'rb') as f: st.download_button('⬇️ Download Reel MP4',f,file_name='instagram_joke_reel.mp4',mime='video/mp4')
    st.video(out)
    st.download_button('⬇️ Download caption + hashtags',f'{caption}\n\n{hashtags}',file_name='instagram_caption.txt')
    st.success('Reel created. Add licensed music in Instagram or use your own permitted audio.')
