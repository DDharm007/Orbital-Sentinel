export default function Home() {
  return <main style={{maxWidth: 1100, margin: "8vh auto", padding: 24}}>
    <p style={{color:"#68d5c5",letterSpacing:2}}>ORBITAL SENTINEL · RESEARCH SYSTEM</p>
    <h1 style={{fontSize:48,marginBottom:8}}>Telemetry intelligence</h1>
    <p style={{color:"#92a6b7",maxWidth:640,lineHeight:1.7}}>A research workspace for NASA SMAP and MSL benchmark telemetry. Data, evaluation metrics, and model outputs appear here only after they are loaded and verified.</p>
    <section style={{marginTop:40,padding:24,background:"#101e2b",border:"1px solid #223548",borderRadius:12}}>
      <strong>Dataset not configured</strong><p style={{color:"#92a6b7",marginBottom:0}}>Acquire the benchmark and register its provenance to begin an analysis. This interface does not represent a live spacecraft connection.</p>
    </section>
  </main>;
}
