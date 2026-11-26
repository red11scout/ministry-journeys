// Runs the workbook in HyperFormula and writes every cell value back for the Python build to compare.
// Usage: node verify_hf.mjs build/workbook.json build/hf_values.json
import { readFileSync, writeFileSync } from 'node:fs'
import { HyperFormula } from 'hyperformula'

const [, , inPath, outPath] = process.argv
const { sheets, sweeps = [] } = JSON.parse(readFileSync(inPath, 'utf8'))
const hf = HyperFormula.buildFromSheets(sheets, { licenseKey: 'gpl-v3' })

// An error cell becomes a string, so it can never equal a number by accident.
const plain = (v) => (v !== null && typeof v === 'object' ? `#ERROR ${v.value ?? v.type}: ${v.message ?? ''}` : v)
const cell = (ref) => hf.simpleCellAddressFromString(ref, 0)
const read = (ref) =>
  ref.includes(':')
    ? hf.getRangeValues(hf.simpleCellRangeFromString(ref, 0)).flat().map(plain)
    : plain(hf.getCellValue(cell(ref)))

const values = Object.fromEntries(
  Object.keys(sheets).map((name) => [name, hf.getSheetValues(hf.getSheetId(name)).map((row) => row.map(plain))]),
)

const results = sweeps.map((sweep) => {
  const original = hf.getCellValue(cell(sweep.cell))
  const out = sweep.values.map((value) => {
    hf.setCellContents(cell(sweep.cell), value)
    return Object.fromEntries(Object.entries(sweep.read).map(([key, ref]) => [key, read(ref)]))
  })
  hf.setCellContents(cell(sweep.cell), original)
  return { cell: sweep.cell, results: out }
})

writeFileSync(outPath, JSON.stringify({ version: HyperFormula.version, node: process.version, values, sweeps: results }))
