// Owned, opt-in WebGPU probe. No downloads, analytics, WebNN calls or NPU claim.
// Load gpu-fixtures.json explicitly; all data are synthetic, not a language model.
async function runPackedInt4Probe(cases) {
  if (!globalThis.isSecureContext || !navigator.gpu) {
    return {passed:false, available:false, reason:'WebGPU unavailable in this secure context'};
  }
  const adapter = await navigator.gpu.requestAdapter();
  if (!adapter) return {passed:false, available:false, reason:'No WebGPU adapter'};
  const device = await adapter.requestDevice();
  const uncaptured = [];
  device.addEventListener('uncapturederror', event => uncaptured.push(event.error.message));
  const shader = `
struct Dimensions { m:u32, k:u32, n:u32, g:u32, }
@group(0) @binding(0) var<storage, read> inputValues:array<f32>;
@group(0) @binding(1) var<storage, read> packedWeights:array<u32>;
@group(0) @binding(2) var<storage, read> scales:array<f32>;
@group(0) @binding(3) var<storage, read_write> outputValues:array<f32>;
@group(0) @binding(4) var<uniform> dims:Dimensions;
@compute @workgroup_size(64)
fn main(@builtin(global_invocation_id) gid:vec3<u32>) {
  let idx=gid.x;
  if (idx>=dims.m*dims.n) { return; }
  let row=idx/dims.n;
  let col=idx%dims.n;
  var acc:f32=0.0;
  for (var kk:u32=0u; kk<dims.k; kk=kk+1u) {
    let logicalIndex=kk*dims.n+col;
    let word=packedWeights[logicalIndex/8u];
    let shift=(logicalIndex%8u)*4u;
    let nibble=(word>>shift)&15u;
    let qvalue=select(i32(nibble),i32(nibble)-16,nibble>=8u);
    let scale=scales[(kk/dims.g)*dims.n+col];
    acc=acc+inputValues[row*dims.k+kk]*f32(qvalue)*scale;
  }
  outputValues[idx]=acc;
}`;
  const buffers = [];
  device.pushErrorScope('validation');
  let diagnostics = [];
  const records = [];
  let validation = null;
  try {
    const module = device.createShaderModule({code:shader, label:'owned-packed-int4-f32-probe'});
    if (module.getCompilationInfo) {
      const info = await module.getCompilationInfo();
      diagnostics = [...info.messages].map(m=>({type:m.type,message:m.message,line:m.lineNum}));
      if (diagnostics.some(m=>m.type==='error')) throw new Error('WGSL compilation error');
    }
    const pipeline = await device.createComputePipelineAsync({layout:'auto',compute:{module,entryPoint:'main'}});
    for (const item of cases) {
      const {m,k,n,group} = item;
      if (!Number.isInteger(m)||!Number.isInteger(k)||!Number.isInteger(n)||!Number.isInteger(group)||
          Math.min(m,k,n,group)<=0||item.a.length!==m*k||item.expected.length!==m*n||
          item.packedWords.length!==Math.ceil(k*n/8)||item.scales.length!==Math.ceil(k/group)*n) {
        throw new Error('Unexpected synthetic fixture shape');
      }
      const make = (array, usage, label) => {
        const buffer = device.createBuffer({size:array.byteLength,usage:usage|GPUBufferUsage.COPY_DST,label});
        buffers.push(buffer);device.queue.writeBuffer(buffer,0,array);return buffer;
      };
      const a = make(new Float32Array(item.a),GPUBufferUsage.STORAGE,'A');
      const weights = make(new Uint32Array(item.packedWords),GPUBufferUsage.STORAGE,'packed signed INT4');
      const scale = make(new Float32Array(item.scales),GPUBufferUsage.STORAGE,'group scales');
      const dimensions = make(new Uint32Array([m,k,n,group]),GPUBufferUsage.UNIFORM,'dimensions');
      const output = device.createBuffer({size:m*n*4,usage:GPUBufferUsage.STORAGE|GPUBufferUsage.COPY_SRC});
      const staging = device.createBuffer({size:m*n*4,usage:GPUBufferUsage.COPY_DST|GPUBufferUsage.MAP_READ});
      buffers.push(output,staging);
      const bindGroup = device.createBindGroup({layout:pipeline.getBindGroupLayout(0),entries:[
        {binding:0,resource:{buffer:a}},{binding:1,resource:{buffer:weights}},
        {binding:2,resource:{buffer:scale}},{binding:3,resource:{buffer:output}},
        {binding:4,resource:{buffer:dimensions}}
      ]});
      const encoder = device.createCommandEncoder();
      const pass = encoder.beginComputePass();
      pass.setPipeline(pipeline);pass.setBindGroup(0,bindGroup);pass.dispatchWorkgroups(Math.ceil(m*n/64));pass.end();
      encoder.copyBufferToBuffer(output,0,staging,0,m*n*4);
      device.queue.submit([encoder.finish()]);
      await staging.mapAsync(GPUMapMode.READ);
      const actual = [...new Float32Array(staging.getMappedRange()).slice()];staging.unmap();
      const errors = actual.map((value,i)=>Math.abs(value-item.expected[i]));
      const mismatches = errors.filter((error,i)=>!Number.isFinite(actual[i])||error>1e-4+1e-5*Math.abs(item.expected[i])).length;
      records.push({seed:item.seed,shape:[m,k,n],group,outputs:actual.length,mismatches,
        maxAbsoluteError:Math.max(...errors),actual,expected:item.expected,
        packedWeightBytes:item.packedWeightBytes,scaleBytes:item.scaleBytes,
        weightAndScaleBytes:item.packedWeightBytes+item.scaleBytes,fp16WeightBytes:k*n*2});
    }
    validation = await device.popErrorScope();
    return {passed:records.length===cases.length&&records.every(r=>r.mismatches===0)&&!validation&&uncaptured.length===0,
      available:true,secureContext:isSecureContext,adapter:{vendor:adapter.info?.vendor,architecture:adapter.info?.architecture},
      shaderCompilationMessages:diagnostics,validationError:validation?.message??null,uncapturedErrors:uncaptured,
      testedCases:records.length,verifiedOutputs:records.reduce((total,r)=>total+r.outputs,0),records,
      tolerance:{absolute:1e-4,relative:1e-5},
      arithmetic:'Signed INT4 is unpacked inside WGSL, then multiplied/accumulated with f32',
      npuExecutionClaimed:false,webnnInvoked:false,languageModelBenchmark:false,
      scope:'Actual WebGPU compute and readback, custom matrix layout; not a native INT4 ALU, NPU or ONNX Runtime benchmark'};
  } finally {
    for (const buffer of buffers) buffer.destroy();
    device.destroy();
  }
}
