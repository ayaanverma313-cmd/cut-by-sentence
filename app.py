import hashlib
import tempfile
from pathlib import Path
import streamlit as st
from editor import parse_srt, match, render
from claude_client import ask,read_json

st.set_page_config(page_title="Cut by Sentence",layout="wide")
st.title("Cut by Sentence")
st.write("Build a cut from dialogue. Choose a take for each line, then export the actual video.")
demo=st.toggle("Use the three illustrated demo takes",value=True)
takes=[]
root=Path(__file__).parent/"samples"
for i in range(1,4):
    if demo:
        takes.append(((root/f"take{i}.mp4").read_bytes(),parse_srt((root/f"take{i}.srt").read_text(encoding="utf8"))))
    else:
        with st.expander(f"Take {i}",expanded=True):
            source=st.file_uploader("Clip",type=["mp4","mov","mkv","webm"],key=f"v{i}")
            captions=st.file_uploader("Timestamped transcript",type=["srt"],key=f"s{i}")
            if source and captions:
                try:takes.append((source.getvalue(),parse_srt(captions.getvalue().decode("utf-8-sig"))))
                except ValueError as e:st.error(str(e))
if len(takes)!=3:st.info("Add one video and its SRT for each of the three takes.");st.stop()
cues=[t[1] for t in takes]
identity=hashlib.sha256(repr(cues).encode()).hexdigest()[:12]
media_id=[hashlib.sha256(t[0]).hexdigest() for t in takes]
rows=[[match(line[2],take) for take in cues] for line in cues[0]]
if st.button("Align dialogue with Claude"):
    try:
        reply=read_json(ask("Match each sentence in take 1 to the nearest semantic equivalent in all three takes. Return a JSON matrix: one row per take-1 cue, three zero-based cue indices per row. Transcripts: "+str(cues)))
        if len(reply)!=len(rows) or not all(len(r)==3 and all(type(x)==int and 0<=x<len(cues[j]) for j,x in enumerate(r)) for r in reply):raise ValueError("Invalid alignment.")
        st.session_state["ai"+identity]=reply
    except Exception as e:st.error(str(e))
rows=st.session_state.get("ai"+identity,rows)
selected=[]
for i,(start,end,line) in enumerate(cues[0]):
    st.subheader(f"{i+1}. {line}")
    a,b=st.columns([1,3])
    take=a.selectbox("Use take",[0,1,2],format_func=lambda j:f"Take {j+1}",key=f"{identity}t{i}")
    idx=b.selectbox("Source sentence",range(len(cues[take])),index=rows[i][take],format_func=lambda j:f"{cues[take][j][0]:.2f}s · {cues[take][j][2]}",key=f"{identity}c{i}.{take}.{rows[i][take]}")
    if st.checkbox("Include in cut",True,key=f"{identity}inc{i}"):selected.append((take,*cues[take][idx][:2]))
edit_key=repr((media_id,selected))
if st.button("Render cut",type="primary",disabled=not selected):
    try:
        with st.spinner("Cutting picture and sound…"),tempfile.TemporaryDirectory() as tmp:
            files=[Path(tmp)/f"take{i}.mp4" for i in range(3)]
            for file,(blob,_) in zip(files,takes):file.write_bytes(blob)
            st.session_state["last"]=(edit_key,render([(files[i],s,e) for i,s,e in selected]))
    except Exception as e:st.error(str(e))
last=st.session_state.get("last")
if last and last[0]==edit_key:
    st.video(last[1])
    st.download_button("Download MP4",last[1],"sentence-cut.mp4","video/mp4")

