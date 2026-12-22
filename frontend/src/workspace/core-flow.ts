import type {Job} from '../types';

export type ImportStep = 1 | 2 | 3;

export function importStep(input:{hasSelection:boolean;submitting:boolean}):ImportStep{
  if(input.submitting)return 3;
  return input.hasSelection?2:1;
}

export type GalleryEmptyKind = 'favorite-empty' | 'filter-empty' | 'library-empty';

export function galleryEmptyState(input:{hasTemporary:boolean;hasBase:boolean;isFavorite:boolean}):GalleryEmptyKind{
  if(input.hasTemporary)return 'filter-empty';
  if(input.isFavorite)return 'favorite-empty';
  if(input.hasBase)return 'filter-empty';
  return 'library-empty';
}

export type JobTerminalOutcome = 'completed'|'failed'|'cancelled'|'interrupted';

export function jobTerminalOutcome(status:string):JobTerminalOutcome|null{
  return status==='completed'||status==='failed'||status==='cancelled'||status==='interrupted'?status:null;
}

/** Clean, finished jobs need no decision, so their panel may close itself. */
export function jobAutoDismiss(job:Pick<Job,'status'|'failed'|'results'>&{preview_failed?:number}):boolean{
  return job.status==='cancelled'||job.status==='completed'&&!job.failed&&!job.preview_failed&&!job.results.length;
}

export interface JobProgressMeta{
  processed:number;
  total:number;
  indeterminate:boolean;
  percent:number|null;
  active:boolean;
  canRetryImport:boolean;
  completedImport:boolean;
}

export function jobProgressMeta(job:Pick<Job,'kind'|'status'|'phase'|'processed'|'total'|'failed'|'preview_processed'|'preview_total'>):JobProgressMeta{
  const processed=job.phase==='previews'?job.preview_processed||0:job.processed;
  const total=job.phase==='previews'?job.preview_total||0:job.total;
  const indeterminate=job.phase==='scanning';
  const active=['running','queued'].includes(job.status);
  const percent=!indeterminate&&total>0
    ?Math.max(0,Math.min(100,Math.round((processed/total)*100)))
    :job.status==='completed'?100:null;
  const canRetryImport=job.kind==='import'&&!active&&(job.status==='failed'||job.status==='interrupted'||job.failed>0);
  const completedImport=job.kind==='import'&&job.status==='completed';
  return {processed,total,indeterminate,percent,active,canRetryImport,completedImport};
}
