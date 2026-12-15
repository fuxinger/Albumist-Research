// Run with Node 22+: node --test mission-control/collaboration/test-a137-annotations.mjs
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {createHash} from 'node:crypto';
import {a137BlobSha,a137AnnotationProject} from './a137-linux.mjs';
const bytes=new TextEncoder().encode('abc\n');
const pin='a'.repeat(40),data={class:'campaign_artifacts',run:'123',attempt:'1',app:pin,findings:[{seed:12,arch:'arm',stage:'bestätigt'}]};
const sample={schema:'a137-finding-annotations/1',run:'123',attempt:'1',app_commit:pin,summary_blob:pin,findings:[{seed:12,primary_arch:'arm',counter_arch:'x64',stage:'bestätigt',app_finding_id:'Z229',rule_label:'zweite Analyse gleich',source_location:'test.swift:1',app_status:'offen',annotation_source_commit:pin}]};
test('Git blob bytes, including newline',async()=>assert.equal(await a137BlobSha(bytes),createHash('sha1').update('blob '+bytes.length+'\0').update(bytes).digest('hex')));
test('matching companion',()=>assert.equal(a137AnnotationProject(data,pin,sample)[0].id,'Z229'));
for(const [name,change] of [['seed',{seed:13}],['counter',{counter_arch:'arm'}],['id',{app_finding_id:'<b>'}],['stage',{stage:'unbestätigt'}],['control',{rule_label:'a\nb'}]])test(name,()=>assert.throws(()=>a137AnnotationProject(data,pin,{...sample,findings:[{...sample.findings[0],...change}]})));
test('wrong blob',()=>assert.throws(()=>a137AnnotationProject(data,'b'.repeat(40),sample)));
test('wrong run',()=>assert.throws(()=>a137AnnotationProject(data,pin,{...sample,run:'124'})));
test('synthetic',()=>assert.throws(()=>a137AnnotationProject({...data,class:'synthetic_example'},pin,sample)));
