import {execFile} from 'node:child_process'
import {promisify} from 'node:util'
import {fileURLToPath} from 'node:url'
import {resolve} from 'node:path'

const invoke = promisify(execFile)
const script = fileURLToPath(new URL('./check.py', import.meta.url))

/** Use a trusted local interpreter. No shell, network access or payment. */
export async function checkDocx(file, {python = process.platform === 'win32' ? 'python' : 'python3'} = {}) {
  let raw
  try {
    raw = (await invoke(python, ['-IBS', script, '--', resolve(file)],
      {timeout: 30000, maxBuffer: 16384, windowsHide: true, shell: false})).stdout
  } catch (e) {
    if (e.code !== 2 || !e.stdout) throw new Error('Local checker unavailable. Verify Python 3.10+.')
    raw = e.stdout
  }
  const check = JSON.parse(raw)
  if (!check.local_only || check.payable !== false || !['review','no_signal','blocked'].includes(check.state)) {
    throw new Error('Unexpected result from local checker.')
  }
  return check
}
