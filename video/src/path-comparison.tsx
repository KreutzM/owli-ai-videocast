import React, {useMemo} from "react";
import type {MotionComparison, Movement, PathComparison} from "./types";

const methods = ["ptp", "lin", "circ"] as const;
const colors = ["#F5FAFF", "#68DCE5", "#FFC979"];
const decimal = new Intl.NumberFormat("de-DE", {minimumFractionDigits: 1, maximumFractionDigits: 1});
const panelStyle = {width: "33.33%", height: "100%", background: "#102632", borderRadius: 8};

const bounds = (series: Record<Movement, number[]>, step: number, zero = false): [number, number] => {
  const values = methods.flatMap(key => series[key]);
  if (zero) values.push(0);
  const low = Math.floor(Math.min(...values) / step) * step;
  const high = Math.ceil(Math.max(...values) / step) * step;
  return [low, Math.max(high, low + step)];
};

const JointTraces: React.FC<{motion: MotionComparison; at: number[]; only?: Movement}> = ({motion, at: [ms, index, fraction], only}) => {
  const {timesMs, angleDeg, speedDegPerS, joint} = motion;
  const duration = timesMs[timesMs.length - 1];
  const charts = useMemo(() => {
    const styles = [
      {name: "Winkel (°)", values: angleDeg, scale: bounds(angleDeg, 10), x: 18, stepped: false},
      {name: "Geschwindigkeit (°/s)", values: speedDegPerS, scale: bounds(speedDegPerS, 5, true), x: 303, stepped: true},
    ];
    return styles.map(chart => {
      const [min, max] = chart.scale;
      const positionX = (t: number) => chart.x + 45 + 208 * t / duration;
      const positionY = (v: number) => 165 - 92 * (v - min) / (max - min);
      const curves = methods.map(key => {
        const values = chart.values[key];
        const first = `M ${positionX(0)} ${positionY(values[0])}`;
        if (!chart.stepped) {
          return first + values.slice(1).map((v, i) => ` L ${positionX(timesMs[i + 1])} ${positionY(v)}`).join("");
        }
        const steps = values.slice(1).map((v, i) => ` H ${positionX(timesMs[i + 1])} V ${positionY(v)}`);
        return first + steps.join("") + ` H ${positionX(duration)}`;
      });
      return {...chart, positionX, positionY, curves};
    });
  }, [angleDeg, duration, speedDegPerS, timesMs]);

  return methods.map((key, method) => {
    if (only && key !== only) return null;
    const angles = angleDeg[key], speeds = speedDegPerS[key];
    const angle = angles[index] + fraction * (angles[index + 1] - angles[index]);
    const speed = ms === duration ? 0 : speeds[index];
    const color = colors[method];
    return <svg key={key} viewBox="0 0 580 235" style={{...panelStyle, width: only ? "55%" : panelStyle.width}}>
      <text x="20" y="28" fill={color} fontSize="27" fontWeight="bold">{key.toUpperCase()}</text>
      <text x="560" y="28" fill="#D6E4EA" fontSize="19" textAnchor="end">{joint} · t = {decimal.format(ms / 1000)} s</text>
      {charts.map((chart, i) => {
        const [min, max] = chart.scale;
        const x0 = chart.positionX(0), x1 = chart.positionX(duration);
        const cursorX = chart.positionX(ms);
        const value = i === 0 ? angle : speed;
        return <g key={chart.name}>
          <text x={chart.x} y="56" fill="#F5FAFF" fontSize="19">{chart.name}</text>
          <text x={x0 - 7} y="78" fill="#B5C7D3" textAnchor="end" fontSize="16">{max}</text>
          <text x={x0 - 7} y="168" fill="#B5C7D3" textAnchor="end" fontSize="16">{min}</text>
          <path d={`M ${x0} 73 H ${x1} M ${x0} 165 H ${x1}`} stroke="#597284" strokeWidth="1.5"/>
          {min < 0 && max > 0 && <path d={`M ${x0} ${chart.positionY(0)} H ${x1}`} stroke="#597284" strokeDasharray="5 5"/>}
          <path d={chart.curves[method]} fill="none" stroke={color} strokeWidth="3"/>
          <line x1={cursorX} x2={cursorX} y1="68" y2="169" stroke="#DCE8EF" strokeDasharray="4 3"/>
          <circle cx={cursorX} cy={chart.positionY(value)} r="4.5" fill={color} stroke="#102632" strokeWidth="1.5"/>
          <text x={x0} y="189" fill="#B5C7D3" fontSize="17">0 s</text>
          <text x={x1} y="189" fill="#B5C7D3" fontSize="17" textAnchor="end">{decimal.format(duration / 1000)} s</text>
          <text x={chart.x + 252} y="218" fill={color} fontSize="22" fontWeight="600" textAnchor="end">
            {decimal.format(value)} {i === 0 ? "°" : "°/s"}
          </text>
        </g>;
      })}
    </svg>;
  });
};

// Common-scale XY projection of FK samples. Deviation uses distance in 3D.
const PathTraces: React.FC<{paths: PathComparison; at: number[] | undefined}> = ({paths, at}) => {
  const start = paths.lin[0], end = paths.lin[paths.lin.length - 1];
  const chord = end.map((v, i) => v - start[i]);
  const length2 = chord.reduce((sum, v) => sum + v * v, 0);
  const distance = (p: number[]) => {
    const progress = length2 > 0 ? p.reduce((sum, v, i) => sum + (v - start[i]) * chord[i], 0) / length2 : 0;
    const t = Math.max(0, Math.min(1, progress));
    return Math.hypot(...p.map((v, i) => v - start[i] - t * chord[i]));
  };
  const all = methods.flatMap(k => paths[k]);
  const lowX = Math.min(...all.map(p => p[0])), highX = Math.max(...all.map(p => p[0]));
  const lowY = Math.min(...all.map(p => p[1])), highY = Math.max(...all.map(p => p[1]));
  const scale = Math.min(125 / Math.max(highX - lowX, .1), 500 / Math.max(highY - lowY, .1));
  const point = (p: number[]) => [290 + (p[1] - (lowY + highY) / 2) * scale, 106 - (p[0] - (lowX + highX) / 2) * scale];
  const a = point(start), b = point(end);

  return methods.map((key, i) => {
    if (paths.only && key !== paths.only) return null;
    const path = paths[key];
    const deviation = Math.max(...path.map(distance)) * 1000;
    const cursor = at && point(path[at[1]].map((v, j) => v + at[2] * (path[at[1] + 1][j] - v)));
    const arcPoint = paths.only === "circ" && point(path[Math.floor(path.length / 2)]);
    return <svg key={key} viewBox="0 0 580 235" style={{...panelStyle, width: paths.only ? "55%" : panelStyle.width}}>
      <text x="20" y="28" fill={colors[i]} fontSize="27" fontWeight="bold">{key.toUpperCase()}</text>
      <text x="560" y="28" fill="#A5B7C7" fontSize="20" textAnchor="end">Draufsicht XY</text>
      <line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke="#8195A1" strokeWidth="2" strokeDasharray="7 6"/>
      <polyline points={path.map(v => point(v).join(",")).join(" ")} fill="none" stroke={colors[i]} strokeWidth="5" strokeLinejoin="round"/>
      <circle cx={a[0]} cy={a[1]} r="6" fill="#F5FAFF"/>
      <circle cx={b[0]} cy={b[1]} r="6" fill="#FFC979"/>
      {arcPoint && <g>
        <circle cx={arcPoint[0]} cy={arcPoint[1]} r="7" fill="#F5FAFF"/>
        <text x={arcPoint[0] + 14} y={arcPoint[1] + 4} fill="#F5FAFF" fontSize="17">Zwischenpunkt</text>
      </g>}
      {cursor && <circle cx={cursor[0]} cy={cursor[1]} r="8" fill="#102632" stroke={colors[i]} strokeWidth="3"/>}
      <line x1="20" y1="191" x2={20 + .1 * scale} y2="191" stroke="#A5B7C7" strokeWidth="3"/>
      <text x="20" y="216" fill="#A5B7C7" fontSize="18">100 mm</text>
      <text x="560" y="216" textAnchor="end" fill="#F5FAFF" fontSize="22">
        Max. 3D-Abstand: {deviation < .01 ? "< 0,01" : decimal.format(deviation)} mm
      </text>
    </svg>;
  });
};

function motionSample(times: number[], clock: number): [number, number, number] {
  const ms = Math.min(Math.max(0, clock), times[times.length - 1]);
  const next = times.findIndex(time => time > ms);
  const i = next === -1 ? times.length - 2 : next - 1;
  return [ms, i, (ms - times[i]) / (times[i + 1] - times[i])];
}

export const PathComparisonPanel: React.FC<{paths: PathComparison; timeMs: number}> = ({paths, timeMs}) => {
  const {motion} = paths;
  const at = motion && motionSample(motion.timesMs, timeMs);
  return <div style={{position: "absolute", top: "61%", height: "23%", left: "3%", right: "3%",
    display: "flex", justifyContent: "center", gap: 16}}>
    {motion && at && timeMs >= motion.showFromMs
      ? <JointTraces motion={motion} at={at} only={paths.only}/> : <PathTraces paths={paths} at={at}/>}
  </div>;
};
