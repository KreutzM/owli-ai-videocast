import React from "react";
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from "remotion";
import type {MathBoardData} from "./types";

type Point = number[];
const axes = ["#E36B64", "#42B58B", "#519AE0"];
const project = ([x,y,z]: Point): Point => [.85*x-.65*y, .36*x+.46*y-z];
const origin = (t: number[][]): Point => t.slice(0,3).map(row=>row[3]);
const tip = (t: number[][], i: number, length: number): Point =>
  origin(t).map((v,j)=>v+length*t[j][i]);

const formatCell = (v: number | string) => typeof v === "number"
  ? (Math.abs(v) < .0005 ? "0" : v.toFixed(3).replace(/\.?0+$/, "")).replace(".", ",").replace("-", "−") : v;

const Matrix: React.FC<{matrix: MathBoardData["steps"][number]["matrices"][number]; size: number}> = ({matrix,size}) => (
  <div style={{minWidth:0, textAlign:"center", flex:1}}>
    <div style={{fontSize:32,color:"#68DCE5",marginBottom:15}}>{matrix.label}</div>
    <div style={{display:"inline-grid",gridTemplateColumns:"repeat("+matrix.rows[0].length+", minmax(0,1fr))",
      position:"relative",padding:"12px 16px",gap:"12px 16px",
      fontSize:size,fontVariantNumeric:"tabular-nums",maxWidth:"100%",boxSizing:"border-box"}}>
      {!matrix.headers&&[false,true].map(right=><div key={String(right)} style={{position:"absolute",top:0,bottom:0,width:12,
        [right?"right":"left"]:0,borderTop:"3px solid #A5B7C7",borderBottom:"3px solid #A5B7C7",
        [right?"borderRight":"borderLeft"]:"3px solid #A5B7C7"}}/>)}
      {matrix.headers?.map((v,i)=><span key={"h"+i} style={{color:"#68DCE5",borderBottom:"2px solid #31556a",fontWeight:700,fontSize:Math.min(size,28)}}>{v}</span>)}
      {matrix.rows.flatMap((row,i)=>row.map((v,j)=><span key={i+"-"+j} style={{whiteSpace:"nowrap",fontSize:Math.min(size,Math.floor(230/Math.max(1,formatCell(v).length)))}}>{formatCell(v)}</span>))}
    </div>
  </div>
);

export const MathBoard: React.FC<{board:MathBoardData; heading:string; sceneStartMs:number}> = ({board,heading,sceneStartMs}) => {
  const frame=useCurrentFrame(), {fps}=useVideoConfig();
  const ms=(frame+Math.ceil(sceneStartMs*fps/1000))*1000/fps-sceneStartMs;
  const step=board.steps.reduce((active,s)=>s.atMs<=ms?s:active,board.steps[0]);
  const geometry=step.frames.length+step.segments.length>0;
  // Fixed camera and scale for the entire scene, rather than rescaling each beat.
  const all=board.steps.flatMap(s=>[
    ...s.frames.flatMap(f=>[origin(f.transform), ...[0,1,2].map(i=>tip(f.transform,i,.23))]),
    ...s.segments.flatMap(l=>[l.from,l.to]),
  ]).map(project);
  const x0=Math.min(0,...all.map(p=>p[0])),x1=Math.max(0,...all.map(p=>p[0]));
  const y0=Math.min(0,...all.map(p=>p[1])),y1=Math.max(0,...all.map(p=>p[1]));
  const scale=Math.min(400,620/Math.max(.5,x1-x0),350/Math.max(.5,y1-y0));
  const xy=(p:Point)=>{const [x,y]=project(p);return [380+(x-(x0+x1)/2)*scale,245+(y-(y0+y1)/2)*scale];};
  const line=(a:Point,b:Point,color:string,width:number)=><line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={color} strokeWidth={width} strokeLinecap="round"/>;
  const size=geometry?(step.matrices.length>1?30:37):(step.matrices.length>1?37:48);
  return <AbsoluteFill style={{background:"#081A2A",color:"#F4F8FB",fontFamily:"DejaVu Sans, sans-serif",padding:"42px 72px",boxSizing:"border-box"}}>
    <div style={{fontSize:45,fontWeight:700,color:"#68DCE5"}}>{heading}</div>
    <div style={{fontSize:37,marginTop:16,fontWeight:600}}>{step.title}</div>
    <div style={{display:"flex",alignItems:"center",gap:28,flex:1,minHeight:0}}>
      {geometry&&<svg viewBox="0 0 760 490" style={{width:step.matrices.length?"43%":"100%",maxHeight:"100%",flexShrink:0}}>
        {step.segments.map((l,i)=>{const a=xy(l.from),b=xy(l.to);return <g key={i}>{line(a,b,l.color,5)}
          {l.label&&<text x={(a[0]+b[0])/2} y={(a[1]+b[1])/2-13} fill={l.color} fontSize="22" textAnchor="middle">{l.label}</text>}</g>;})}
        {step.frames.map((f,i)=>{const a=xy(origin(f.transform));return <g key={i}>
          {[0,1,2].map(j=>{const b=xy(tip(f.transform,j,.23));return <g key={j}>{line(a,b,axes[j],4)}
          <circle cx={b[0]} cy={b[1]} r="4" fill={axes[j]}/><text x={b[0]+6} y={b[1]-6} fill={axes[j]} fontSize="19">{["x","y","z"][j]}</text></g>;})}
          <circle cx={a[0]} cy={a[1]} r="5" fill="#F4F8FB"/><text x={a[0]+9} y={a[1]+25} fill="#F4F8FB" fontSize="23">{f.label}</text>
        </g>;})}
      </svg>}
      {step.matrices.length>0&&<div style={{display:"flex",flex:1,minWidth:0,gap:16,alignItems:"center"}}>
        {step.matrices.map((matrix,i)=><Matrix matrix={matrix} size={size} key={i}/>)}
      </div>}
    </div>
    <div style={{fontSize:32,lineHeight:1.25,borderTop:"2px solid #31556a",paddingTop:20,minHeight:80}}>{step.detail}</div>
  </AbsoluteFill>;
};
