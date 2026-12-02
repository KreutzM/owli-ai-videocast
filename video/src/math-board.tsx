import React from "react";
import {AbsoluteFill, useCurrentFrame, useVideoConfig} from "remotion";
import type {ReactNode} from "react";
import type {MathBoardData, TransformProductData} from "./types";

type Point = number[];
const axes = ["#E36B64", "#42B58B", "#519AE0"];
const project = ([x,y,z]: Point): Point => [.85*x-.65*y, .36*x+.46*y-z];
const origin = (t: number[][]): Point => t.slice(0,3).map(row=>row[3]);
const tip = (t: number[][], i: number, length: number): Point =>
  origin(t).map((v,j)=>v+length*t[j][i]);

const formatCell = (v: number | string) => typeof v === "number"
  ? (Math.abs(v) < .0005 ? "0" : v.toFixed(3).replace(/\.?0+$/, "")).replace(".", ",").replace("-", "−") : v;

const Matrix: React.FC<{matrix: MathBoardData["steps"][number]["matrices"][number]; size: number; width: number}> = ({matrix,size,width}) => (
  <div style={{minWidth:0, textAlign:"center", flex:1}}>
    <div style={{fontSize:32,color:"#68DCE5",marginBottom:15}}>{matrix.label}</div>
    <div style={{display:"inline-grid",width:"100%",gridTemplateColumns:"repeat("+matrix.rows[0].length+", minmax(0,1fr))",
      position:"relative",padding:"12px 16px",gap:"12px 16px",
      fontSize:size,fontVariantNumeric:"tabular-nums",maxWidth:"100%",boxSizing:"border-box"}}>
      {!matrix.headers&&[false,true].map(right=><div key={String(right)} style={{position:"absolute",top:0,bottom:0,width:12,
        [right?"right":"left"]:0,borderTop:"3px solid #A5B7C7",borderBottom:"3px solid #A5B7C7",
        [right?"borderRight":"borderLeft"]:"3px solid #A5B7C7"}}/>)}
      {matrix.headers?.map((v,i)=><span key={"h"+i} style={{color:"#68DCE5",borderBottom:"2px solid #31556a",fontWeight:700,fontSize:Math.min(size,28,Math.floor((width/matrix.rows[0].length-16)/Math.max(1,v.length*.68)))}}>{v}</span>)}
      {matrix.rows.flatMap((row,i)=>row.map((v,j)=><span key={i+"-"+j} style={{whiteSpace:"nowrap",fontSize:Math.min(size,Math.floor((width/matrix.rows[0].length-16)/Math.max(1,formatCell(v).length*.68)))}}>{formatCell(v)}</span>))}
    </div>
  </div>
);

export const MathBoard: React.FC<{board:MathBoardData; heading:string; sceneStartMs:number; cad?:ReactNode; product?:TransformProductData}> = ({board,heading,sceneStartMs,cad,product}) => {
  const frame=useCurrentFrame(), {fps}=useVideoConfig();
  const ms=(frame+Math.ceil(sceneStartMs*fps/1000))*1000/fps-sceneStartMs;
  const active=product?.highlights.find(beat=>beat.startMs<=ms&&ms<beat.endMs)?.factor;
  const step=board.steps.reduce((active,s)=>s.atMs<=ms?s:active,board.steps[0]);
  const motion=step.rotationMotion;
  const angle=motion ? motion.angleRad*Math.max(0,Math.min(1,(ms-step.atMs)/(motion.endMs-step.atMs))) : 0;
  const c=Math.cos(angle), sin=Math.sin(angle);
  const r=motion?.axis==="x"?[[1,0,0,0],[0,c,-sin,0],[0,sin,c,0],[0,0,0,1]]
    :motion?.axis==="y"?[[c,0,sin,0],[0,1,0,0],[-sin,0,c,0],[0,0,0,1]]
    :[[c,-sin,0,0],[sin,c,0,0],[0,0,1,0],[0,0,0,1]];
  const matrices=motion?[...step.matrices,{label:motion.label,rows:r.map(row=>[0,1,2,3].map(j=>
    row.reduce((sum,v,i)=>sum+v*motion.base[i][j],0)))}]:step.matrices;
  const geometry=step.frames.length+step.segments.length>0;
  const split=Boolean(cad)||board.steps.some(s=>s.frames.length+s.segments.length>0&&s.matrices.length>0);
  // Fixed camera and scale for the entire scene, rather than rescaling each beat.
  const all=board.steps.flatMap(s=>[
    ...s.frames.flatMap(f=>[origin(f.transform), ...[0,1,2].map(i=>tip(f.transform,i,.23))]),
    ...s.segments.flatMap(l=>[l.from,l.to]),
  ]).map(project);
  const x0=Math.min(0,...all.map(p=>p[0])),x1=Math.max(0,...all.map(p=>p[0]));
  const y0=Math.min(0,...all.map(p=>p[1])),y1=Math.max(0,...all.map(p=>p[1]));
  const scale=Math.min(400,620/Math.max(.5,x1-x0),350/Math.max(.5,y1-y0));
  const xy=(p:Point)=>{const [x,y]=project(p);return [380+(x-(x0+x1)/2)*scale,245+(y-(y0+y1)/2)*scale];};
  const line=(a:Point,b:Point,color:string,width:number,dashed=false)=><line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={color} strokeWidth={width} strokeLinecap="round" strokeDasharray={dashed?"8 6":undefined}/>;
  type Label = {text:string; anchor:Point; color:string; priority:number};
  const candidates: Label[] = [
    ...step.frames.map(f=>({text:f.label,anchor:xy(origin(f.transform)),color:"#F4F8FB",priority:0})),
    ...step.segments.filter(l=>l.label).map(l=>({text:l.label!,anchor:xy(l.from.map((v,i)=>(v+l.to[i])/2)),color:l.color,priority:1})),
    ...step.frames.flatMap(f=>[0,1,2].map(j=>({text:["x","y","z"][j],anchor:xy(tip(f.transform,j,.23)),color:axes[j],priority:2}))),
  ];
  const merged: Label[]=[];
  for(const label of candidates){
    const same=merged.find(l=>l.priority===label.priority&&l.color===label.color&&Math.hypot(l.anchor[0]-label.anchor[0],l.anchor[1]-label.anchor[1])<7);
    if(same){if(!same.text.split(" / ").includes(label.text))same.text+=" / "+label.text;}
    else merged.push({...label});
  }
  const placed: (Label & {x:number;y:number;w:number})[]=[];
  for(const label of merged.sort((a,b)=>a.priority-b.priority)){
    const w= Math.max(22,label.text.length*13+12);
    const [ax,ay]=label.anchor;
    const offsets:Point[]=[[0,-25],[0,30],[45,-25],[-45,-25],[45,30],[-45,30]];
    for(let radius=60;radius<=360;radius+=30) for(let j=0;j<12;j++)
      offsets.push([radius*Math.cos(j*Math.PI/6),radius*Math.sin(j*Math.PI/6)]);
    const fits=(x:number,y:number)=>x-w/2>=8&&x+w/2<=752&&y>=14&&y<=476&&
      placed.every(p=>Math.abs(p.x-x)>(p.w+w)/2+5||Math.abs(p.y-y)>28);
    const offset=offsets.find(([dx,dy])=>fits(ax+dx,ay+dy));
    if(offset)placed.push({...label,x:ax+offset[0],y:ay+offset[1],w});
    else if(label.priority<2)throw new Error("Cannot place mandatory math board label: "+label.text);
  }
  const size=(geometry||cad)?(matrices.length>1?30:37):(matrices.length>1?37:48);
  return <AbsoluteFill style={{background:"#081A2A",color:"#F4F8FB",fontFamily:"DejaVu Sans, sans-serif",padding:"42px 72px",boxSizing:"border-box"}}>
    <div style={{fontSize:45,fontWeight:700,color:"#68DCE5"}}>{heading}</div>
    <div style={{fontSize:37,marginTop:16,fontWeight:600}}>{step.title}{motion&&<span style={{color:"#68DCE5"}}> · {formatCell(angle*180/Math.PI)}°</span>}</div>
    {product&&<div style={{fontSize:35,marginTop:10,display:"flex",gap:12}}><span>{product.left} =</span>{product.factors.map((factor,i)=><span key={i} style={{color:i===active?product.accent:undefined}}>{i?"· ":""}{factor}</span>)}</div>}
    <div style={{display:"flex",alignItems:"center",gap:28,flex:1,minHeight:0}}>
      {cad?<div style={{position:"relative",width:760,height:490,flexShrink:0}}>{cad}</div>:(geometry||split)&&<svg viewBox="0 0 760 490" style={{width:split||step.matrices.length?"43%":"100%",maxHeight:"100%",flexShrink:0}}>
        {step.segments.map((l,i)=>{const a=xy(l.from),b=xy(l.to);return <g key={i}>
          {line(a,b,l.color,5,i===0&&l.label==="z vorher")}
          {l.label?.startsWith("a")&&<>{[a,b].map((p,j)=><circle key={j} cx={p[0]} cy={p[1]} r="6" fill={l.color}/>)}</>}
        </g>;})}
        {step.frames.map((f,i)=>{const a=xy(origin(f.transform));return <g key={f.label}>
          {[0,1,2].map(j=>{const b=xy(tip(f.transform,j,.23));return <g key={j}>
          {line(a,b,axes[j],5,i===0&&step.frames.length>1)}
          <circle cx={b[0]} cy={b[1]} r="4" fill={axes[j]}/></g>;})}
          <circle cx={a[0]} cy={a[1]} r="5" fill="#F4F8FB"/>
        </g>;})}
        {placed.map((p,i)=><g key={i}>
          <line x1={p.anchor[0]} y1={p.anchor[1]} x2={p.x} y2={p.y} stroke={p.color} strokeWidth="1.2" strokeOpacity=".7"/>
          <rect x={p.x-p.w/2} y={p.y-13} width={p.w} height="26" rx="4" fill="#081A2A" stroke={p.color} strokeOpacity=".5"/>
          <text x={p.x} y={p.y+6} fill={p.color} fontSize="19" textAnchor="middle">{p.text}</text>
        </g>)}
      </svg>}
      {matrices.length>0&&<div style={{display:"flex",flex:1,minWidth:0,gap:16,alignItems:"center"}}>
        {matrices.map((matrix,i)=><Matrix matrix={matrix} size={size} width={((geometry||split||cad)?970:1776)/matrices.length-24} key={i}/>)}
      </div>}
    </div>
    <div style={{fontSize:32,lineHeight:1.25,borderTop:"2px solid #31556a",paddingTop:20,minHeight:80}}>{step.detail}</div>
  </AbsoluteFill>;
};
