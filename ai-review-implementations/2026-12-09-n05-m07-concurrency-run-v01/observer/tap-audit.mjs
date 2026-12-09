// Deliberately strict: raw TAP is retained by the outer observer; wrappers are
// evidence about a file process and never substitutes for named test cases.
export function auditTap(text,expectedNames,expectedFiles=[]){
 const issues=[],terminals=[],summary={},summaryCounts={};let current=null;
 for(const line of text.split(/\r?\n/)){
  const match=line.match(/^(\s*)(not ok|ok)\s+(\d+)(?:\s+-)?\s*(.*)$/);
  if(match){const parts=match[4].split(/\s+#\s+(?=SKIP|TODO)/i);current={ok:match[2]==='ok',number:Number(match[3]),name:parts[0].trim(),directive:parts[1]??null,indent:match[1].length,raw_line:line,diagnostics:{}};terminals.push(current);continue;}
  const field=line.match(/^\s+(exitCode|signal|failureType|code):\s*(.*)$/);
  if(current&&field){const raw=field[2];current.diagnostics[field[1]]=raw==='null'||raw==='~'?null:/^-?\d+$/.test(raw)?Number(raw):raw.replace(/^['"]|['"]$/g,'');}
  const count=line.match(/^# (tests|suites|pass|fail|cancelled|skipped|todo|duration_ms) (\d+(?:\.\d+)?)$/);
  if(count){summary[count[1]]=Number(count[2]);summaryCounts[count[1]]=(summaryCounts[count[1]]??0)+1;}
 }
 const selected=terminals.filter(t=>expectedNames.includes(t.name));
 const matchedEntry=name=>expectedFiles.find(file=>file===name||file===name.replaceAll('\\\\','\\'));
 const wrappers=terminals.filter(t=>!t.ok&&matchedEntry(t.name)).map(t=>({...t,matched_entry:matchedEntry(t.name),exit_code:t.diagnostics.exitCode??null,signal:t.diagnostics.signal??null}));
 const unexpected=terminals.filter(t=>!expectedNames.includes(t.name)&&!wrappers.some(w=>w.raw_line===t.raw_line));
 const missing=expectedNames.filter(name=>!selected.some(t=>t.name===name&&!t.directive));
 const duplicates=expectedNames.filter(name=>selected.filter(t=>t.name===name).length>1);
 const passed=selected.filter(t=>t.ok&&!t.directive).length;
 const bailouts=text.split(/\r?\n/).filter(line=>/^\s*Bail out!/i.test(line));
 if(new Set(expectedNames).size!==expectedNames.length)issues.push({code:'DUPLICATE_EXPECTATIONS'});
 if(missing.length)issues.push({code:'MISSING_CASES',names:missing});
 if(duplicates.length)issues.push({code:'DUPLICATE_CASES',names:duplicates});
 if(unexpected.length)issues.push({code:'UNEXPECTED_TERMINALS'});
 if(wrappers.length)issues.push({code:'FILE_FAILURE_WRAPPER'});
 if(terminals.some(t=>t.directive))issues.push({code:'DIRECTIVE_NOT_EXECUTED'});
 if(terminals.some(t=>t.indent))issues.push({code:'UNEXPECTED_NESTED_TERMINAL'});
 if(terminals.some((t,i)=>t.number!==i+1))issues.push({code:'TERMINAL_NUMBER_SEQUENCE'});
 const expectedSummary={tests:terminals.length,pass:terminals.filter(t=>t.ok&&!t.directive).length,fail:terminals.filter(t=>!t.ok&&!t.directive).length,cancelled:0,skipped:terminals.filter(t=>/^SKIP\b/i.test(t.directive??'')).length,todo:terminals.filter(t=>/^TODO\b/i.test(t.directive??'')).length};
 for(const [name,value] of Object.entries(expectedSummary))if(summaryCounts[name]!==1||summary[name]!==value)issues.push({code:'TAP_SUMMARY_MISMATCH',name,expected:value,actual:summary[name]??null,count:summaryCounts[name]??0});
 const plans=text.split(/\r?\n/).filter(line=>/^1\.\.\d+$/.test(line));
 if(plans.length!==1||plans[0]!==`1..${terminals.length}`)issues.push({code:'TAP_PLAN_MISMATCH'});
 if(!text.startsWith('TAP version 13\n')&&!text.startsWith('TAP version 13\r\n'))issues.push({code:'TAP_VERSION_MISSING'});
 if(bailouts.length)issues.push({code:'TAP_BAILOUT',raw:bailouts});
 const failed=terminals.some(t=>!t.ok&&!t.directive)||bailouts.length>0||(summary.fail??0)>0;
 return {complete:issues.length===0&&!failed&&passed===expectedNames.length&&terminals.length===expectedNames.length,failed,expected_count:expectedNames.length,passed,missing,duplicates,unexpected,file_wrappers:wrappers,terminals,summary,issues};
}
