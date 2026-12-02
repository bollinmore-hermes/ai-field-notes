(async () => {
  const result={date:new Date().toISOString(),userAgent:navigator.userAgent,secureContext:isSecureContext,webgpu:!!navigator.gpu,webnn:!!navigator.ml,kind:'WebGPU vector-add capability/correctness smoke test; NOT model inference or training'};
  if(!navigator.gpu)return {...result,skipped:'API unavailable'};
  const adapter=await navigator.gpu.requestAdapter();
  if(!adapter)return {...result,skipped:'No adapter'};
  result.adapter={vendor:adapter.info.vendor,architecture:adapter.info.architecture,description:adapter.info.description,shaderF16:adapter.features.has('shader-f16')};
  const device=await adapter.requestDevice();
  const buffers=[];
  try {
    device.pushErrorScope('validation');
    const N=65536,bytes=N*4;
    const input=fn=>{const b=device.createBuffer({size:bytes,usage:GPUBufferUsage.STORAGE,mappedAtCreation:true});const v=new Float32Array(b.getMappedRange());for(let i=0;i<N;i++)v[i]=fn(i);b.unmap();buffers.push(b);return b;};
    const a=input(i=>i%1024),b=input(i=>i%97);
    const out=device.createBuffer({size:bytes,usage:GPUBufferUsage.STORAGE|GPUBufferUsage.COPY_SRC});buffers.push(out);
    const staging=device.createBuffer({size:bytes,usage:GPUBufferUsage.COPY_DST|GPUBufferUsage.MAP_READ});buffers.push(staging);
    const start=performance.now();
    const module=device.createShaderModule({code:`@group(0) @binding(0) var<storage,read> a:array<f32>;
@group(0) @binding(1) var<storage,read> b:array<f32>;
@group(0) @binding(2) var<storage,read_write> c:array<f32>;
@compute @workgroup_size(256) fn main(@builtin(global_invocation_id) id:vec3<u32>){let i=id.x;if(i<arrayLength(&a)){c[i]=a[i]+b[i];}}`});
    const info=await module.getCompilationInfo();
    const compilationErrors=info.messages.filter(m=>m.type==='error').map(m=>m.message);
    if(compilationErrors.length)throw new Error(compilationErrors.join('\n'));
    const pipeline=await device.createComputePipelineAsync({layout:'auto',compute:{module,entryPoint:'main'}});
    const bind=device.createBindGroup({layout:pipeline.getBindGroupLayout(0),entries:[{binding:0,resource:{buffer:a}},{binding:1,resource:{buffer:b}},{binding:2,resource:{buffer:out}}]});
    result.pipelineSetupMs=performance.now()-start;
    const runs=[];
    for(let run=0;run<7;run++){
      const t=performance.now();
      const encoder=device.createCommandEncoder();const pass=encoder.beginComputePass();pass.setPipeline(pipeline);pass.setBindGroup(0,bind);pass.dispatchWorkgroups(Math.ceil(N/256));pass.end();encoder.copyBufferToBuffer(out,0,staging,0,bytes);device.queue.submit([encoder.finish()]);
      await staging.mapAsync(GPUMapMode.READ);
      const mapReadyMs=performance.now()-t;
      const values=new Float32Array(staging.getMappedRange());let mismatches=0;
      for(let i=0;i<N;i++)if(values[i]!==i%1024+i%97)mismatches++;
      staging.unmap();runs.push({run,elements:N,mismatches,submitToReadbackMs:mapReadyMs});
    }
    result.runs=runs;result.allCorrect=runs.every(r=>r.mismatches===0);
    result.validationError=(await device.popErrorScope())?.message??null;
    result.limitations=['No ONNX, neural network, token generation, model weights, or paid API used','Timings include command submission, GPU compute, copy, map and scheduling; not pure GPU time','One headless Chromium session, one adapter, seven runs; no throughput ranking or cross-device claim'];
    return result;
  } finally {for(const b of buffers)b.destroy();device.destroy();}
})()
