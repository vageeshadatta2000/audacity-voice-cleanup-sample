const userFileInput = document.getElementById("userFile");
const compareBtn = document.getElementById("compareBtn");
const statusEl = document.getElementById("status");
const userPlayer = document.getElementById("userPlayer");
const badge = document.getElementById("badge");

const refRmsEl = document.getElementById("refRms");
const yourRmsEl = document.getElementById("yourRms");
const refPeakEl = document.getElementById("refPeak");
const yourPeakEl = document.getElementById("yourPeak");
const diffRmsEl = document.getElementById("diffRms");

let uploadedBuffer = null;

function setStatus(msg) {
  statusEl.textContent = msg;
}

function setBadge(text, type) {
  badge.textContent = text;
  badge.className = `badge ${type}`;
}

function dbfs(x) {
  if (!Number.isFinite(x) || x <= 0) return -120;
  return 20 * Math.log10(x);
}

function rms(arr) {
  if (!arr.length) return 0;
  let sum = 0;
  for (let i = 0; i < arr.length; i += 1) {
    sum += arr[i] * arr[i];
  }
  return Math.sqrt(sum / arr.length);
}

function peak(arr) {
  let p = 0;
  for (let i = 0; i < arr.length; i += 1) {
    const a = Math.abs(arr[i]);
    if (a > p) p = a;
  }
  return p;
}

function toMono(buffer) {
  const channels = buffer.numberOfChannels;
  const len = buffer.length;
  if (channels === 1) {
    return buffer.getChannelData(0);
  }
  const mono = new Float32Array(len);
  for (let ch = 0; ch < channels; ch += 1) {
    const data = buffer.getChannelData(ch);
    for (let i = 0; i < len; i += 1) {
      mono[i] += data[i] / channels;
    }
  }
  return mono;
}

function fmtDb(v) {
  return `${v.toFixed(2)} dBFS`;
}

async function decodeFile(file) {
  const ctx = new AudioContext();
  try {
    const bytes = await file.arrayBuffer();
    return await ctx.decodeAudioData(bytes);
  } finally {
    await ctx.close();
  }
}

async function decodeUrl(url) {
  const ctx = new AudioContext();
  try {
    const res = await fetch(url);
    if (!res.ok) {
      throw new Error(`Failed to load ${url} (${res.status})`);
    }
    const bytes = await res.arrayBuffer();
    return await ctx.decodeAudioData(bytes);
  } finally {
    await ctx.close();
  }
}

userFileInput.addEventListener("change", async (event) => {
  const file = event.target.files?.[0];
  if (!file) {
    uploadedBuffer = null;
    compareBtn.disabled = true;
    setStatus("Load a file to start.");
    return;
  }

  try {
    uploadedBuffer = await decodeFile(file);
    userPlayer.src = URL.createObjectURL(file);
    compareBtn.disabled = false;
    setStatus(`Loaded ${file.name}. Ready to compare.`);
    setBadge("Pending", "pending");
  } catch (err) {
    uploadedBuffer = null;
    compareBtn.disabled = true;
    setStatus(`Could not decode file: ${err.message}`);
  }
});

compareBtn.addEventListener("click", async () => {
  if (!uploadedBuffer) {
    setStatus("Upload a file first.");
    return;
  }

  compareBtn.disabled = true;
  setStatus("Comparing against reference...");

  try {
    const refBuffer = await decodeUrl("../assets/reference/voice_clean_reference.wav");

    if (refBuffer.sampleRate !== uploadedBuffer.sampleRate) {
      throw new Error(
        `Sample-rate mismatch. Reference is ${refBuffer.sampleRate} Hz, your file is ${uploadedBuffer.sampleRate} Hz.`
      );
    }

    const ref = toMono(refBuffer);
    const you = toMono(uploadedBuffer);

    const n = Math.min(ref.length, you.length);
    if (n === 0) {
      throw new Error("Audio appears empty.");
    }

    const refSlice = ref.subarray(0, n);
    const youSlice = you.subarray(0, n);
    const diff = new Float32Array(n);
    for (let i = 0; i < n; i += 1) {
      diff[i] = refSlice[i] - youSlice[i];
    }

    const refRms = dbfs(rms(refSlice));
    const yourRms = dbfs(rms(youSlice));
    const refPeak = dbfs(peak(refSlice));
    const yourPeak = dbfs(peak(youSlice));
    const diffRms = dbfs(rms(diff));

    refRmsEl.textContent = fmtDb(refRms);
    yourRmsEl.textContent = fmtDb(yourRms);
    refPeakEl.textContent = fmtDb(refPeak);
    yourPeakEl.textContent = fmtDb(yourPeak);
    diffRmsEl.textContent = fmtDb(diffRms);

    if (diffRms < -24) {
      setBadge("PASS", "pass");
    } else {
      setBadge("CHECK SETTINGS", "check");
    }

    setStatus(`Compared ${n.toLocaleString()} samples at ${refBuffer.sampleRate} Hz.`);
  } catch (err) {
    setStatus(err.message);
    setBadge("Pending", "pending");
  } finally {
    compareBtn.disabled = false;
  }
});
