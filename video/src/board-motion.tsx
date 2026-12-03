import React from "react";
import {Matrix4, Vector3} from "three";
import {boardProjection, normalState, postLabelBox} from "./board-motion-math";
import type {BoardPoint as Point, evaluateBoardMotion} from "./board-motion-math";
import type {BoardMotionView, MathBoardData} from "./types";

type Step = MathBoardData["steps"][number];
type Vector = [number, number, number];
const axes = ["#E36B64", "#42B58B", "#519AE0"];
const names = ["x","y","z"];
const accent = "#68DCE5", measure = "#D99239", reference = "#8195A5";
const zero = new Vector3();
const axis = (i: number) => new Vector3().setComponent(i,1);
type Motion = ReturnType<typeof evaluateBoardMotion>;
const position = (transform: Matrix4) => new Vector3().setFromMatrixPosition(transform);
const middle = (a: Point,b: Point): Point => [(a[0]+b[0])/2,(a[1]+b[1])/2];

export const MotionGeometry: React.FC<{
  view: BoardMotionView; motion: Motion; segments: Step["segments"]; format: (value: number)=>string; width?: number | string;
}> = ({view,motion,segments,format,width=900}) => {
  const project = boardProjection(view.camera);
  const path = (points: Point[], color: string, width: number, dash?: string) =>
    <polyline points={points.map(p=>p.join(",")).join(" ")} fill="none" stroke={color}
      strokeWidth={width} strokeDasharray={dash} strokeLinecap="round" strokeLinejoin="round"/>;
  const dot = ([atX,atY]: Point,color:string,r=7) => <circle cx={atX} cy={atY} r={r} fill={color} stroke="#081A2A" strokeWidth="2"/>;
  const label = ([atX,atY]: Point,text:string,color:string) =>
    <text x={atX} y={atY} fill={color} stroke="#0B2132" strokeWidth="7" paintOrder="stroke"
      textAnchor="middle" dominantBaseline="central" fontSize="27" fontWeight="700">{text}</text>;
  const arrowHead = (a: Point,b: Point,color:string, size:number) => {
    const dx=b[0]-a[0], dy=b[1]-a[1], length=Math.hypot(dx,dy);
    if(length<2)return null;
    const px=dx/length*size,py=dy/length*size;
    return <polygon fill={color} points={`${b[0]},${b[1]} ${b[0]-px+py*.46},${b[1]-py-px*.46} ${b[0]-px-py*.46},${b[1]-py+px*.46}`}/>;
  };
  const arrow = (a: Point,b: Point,color:string,width=5) =>
    <>{path([a,b],color,width)}{arrowHead(a,b,color,16)}</>;
  const triad = (t:Matrix4,ghost:boolean) => {
    const p = project(position(t));
    return <g opacity={ghost ? .72 : 1}>
      {axes.map((color,i)=>{
        const end=project(axis(i).multiplyScalar(ghost ? .34 : .29).applyMatrix4(t));
        const dx=end[0]-p[0],dy=end[1]-p[1],len=Math.hypot(dx,dy);
        return <g key={i}>
          {ghost?path([p,end],reference,5,"9 8"):arrow(p,end,color)}
          {!ghost&&len>24&&label([end[0]+dx/len*18,end[1]+dy/len*18],names[i],color)}
        </g>;
      })}
      {dot(p,ghost?reference:"#F4F8FB")}
    </g>;
  };
  let subject: React.ReactNode;
  if (view.type==="construction"&&motion.type==="construction") {
    const [a,b]=motion.feet.map(project);
    const anchor=middle(a,b);
    const {normal, distance, axes: jointAxes, orthogonal} = normalState(motion.feet, segments);
    const square = motion.phase >= 1 && orthogonal && jointAxes.map((direction, i) => {
      const foot = motion.feet[i];
      const side = normal.clone().normalize().multiplyScalar(i === 0 ? .12 : -.12);
      const along = direction.clone().multiplyScalar(.12);
      const points = [foot.clone().add(along), foot.clone().add(along).add(side), foot.clone().add(side)];
      return <g key={i}>{path(points.map(project),"#F4F8FB",4)}</g>;
    });
    subject=<>
      {path([a,b],measure,6,motion.phase<1?"8 6":undefined)}
      {square}
      {dot(a,accent,10)}{dot(b,accent,10)}
      {distance < 1e-8
        ? label([a[0]-55,a[1]+32],view.footLabels.join(" = "),accent)
        : <>{label([a[0]-34,a[1]+32],view.footLabels[0],accent)}
          {label([b[0]+32,b[1]+29],view.footLabels[1],accent)}</>}
      {motion.phase>=1&&label([anchor[0]+26,anchor[1]-39],`${view.distanceLabel} = ${format(motion.distance)} m`,measure)}
    </>;
  }
  if (view.type==="rigid"&&motion.type==="rigid") {
    const {start,moving,final,value,output}=motion;
    const {kind,axis:dimension,space,post}=view.primitive;
    const before=project(position(start)), after=project(position(moving));
    const arc = kind === "rotate" && Array.from({length:25},(_,i)=>{
      const theta=value*i/24;
      const p=axis((dimension+1)%3).multiplyScalar(.42*Math.cos(theta))
        .addScaledVector(axis((dimension+2)%3),.42*Math.sin(theta));
      return project(space==="local"?p.applyMatrix4(start):p);
    });
    const outputPoint = output && project(view.probe?.fixed ? new Vector3(...view.probe.vector) : output);
    const originTrack = kind==="rotate"&&space==="world"&&position(start).lengthSq()>.001
      ? Array.from({length:25},(_,i)=>project(position(start).applyAxisAngle(axis(dimension), value*i/24)))
      : null;
    const linkEnd = post && project(position(final));
    const probeStart = view.probe?.w===1?after:project(zero);
    const callout = view.postCallout && postLabelBox(view.postCallout);
    const calloutEdge: Point | null = callout && linkEnd
      ? [view.postCallout === "left" ? callout.x + callout.width : callout.x, callout.y + callout.height / 2]
      : null;
    const originOfArm = project(zero);
    const tcp = position(final);
    const tcpHorizontal = project(new Vector3(tcp.x,0,0));
    const tcpVertical = project(new Vector3(0,tcp.y,0));
    subject=<>
      {calloutEdge && linkEnd && path([
        calloutEdge, [linkEnd[0] + (view.postCallout === "left" ? -32 : 32), linkEnd[1] + 42], linkEnd,
      ], accent, 2, "6 7")}
      {!post&&triad(start,true)}
      {originTrack&&path(originTrack,accent,4,"8 6")}
      {arc&&arc.length>1&&<>{path(arc,measure,6)}{arrowHead(arc[23],arc[24],measure,17)}</>}
      {kind==="translate"&&Math.abs(value)>.005&&arrow(before,after,measure,6)}
      {post&&linkEnd&&<>
        {path([linkEnd,tcpHorizontal,originOfArm,tcpVertical,linkEnd],reference,3,"7 7")}
        {path([after,linkEnd],accent,12)}
        {!callout && label([linkEnd[0]+44,linkEnd[1]-18],view.postLabel??"TCP",accent)}
      </>}
      {outputPoint&&(view.probe!.w===1 ? path([probeStart,outputPoint],accent,4,"9 6") : arrow(probeStart,outputPoint,accent,7))}
      {triad(final,false)}
      {callout && linkEnd && <>
        <rect {...callout} rx="8" fill="#081A2A" stroke={accent} strokeWidth="1.5"/>
        <text x={callout.x + callout.width / 2} y={callout.y + callout.height / 2}
          textAnchor="middle" dominantBaseline="central" fill={accent} fontSize="27" fontWeight="700"
          textLength={(view.postLabel ?? "TCP").length > 11 ? 178 : undefined}
          lengthAdjust="spacingAndGlyphs">{view.postLabel ?? "TCP"}</text>
      </>}
      {outputPoint&&<>
        {dot(outputPoint,accent,8)}
        {label([outputPoint[0]+14,outputPoint[1]-29],(view.probe!.fixed?view.probe!.inputLabel:view.probe!.outputLabel),accent)}
      </>}
    </>;
  }
  return <svg viewBox="0 0 900 535" style={{width,maxHeight:"100%",flexShrink:0}}
    fontFamily="DejaVu Sans, sans-serif">
    <rect x="2" y="2" width="896" height="531" rx="20" fill="#0B2132" stroke="#264658" strokeWidth="2"/>
    {segments.map((segment,i)=>{
      const a=project(new Vector3(...segment.from as Vector)),b=project(new Vector3(...segment.to as Vector));
      return <g key={segment.label??i}>
        {arrow(a,b,segment.color,segment.label?5:10)}
        {segment.label&&label([b[0]+24,b[1]-12],segment.label,segment.color)}
      </g>;
    })}
    {subject}
  </svg>;
};
