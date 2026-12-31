import { Component, OnDestroy, OnInit, computed, inject, signal } from '@angular/core';
import { DatePipe, JsonPipe } from '@angular/common';
import { HttpClient, HttpErrorResponse } from '@angular/common/http';
import { FormsModule } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { firstValueFrom } from 'rxjs';

interface Project { id: string; name: string }
interface Definition { id: string; document: { name: string } }
interface Run {
  id: string;
  experiment_id: string;
  created_at: string;
  started_at: string | null;
  finished_at: string | null;
  status: string;
  verdict: string | null;
  cancel_requested: boolean;
}
interface Proposal {
  experiment: { name: string };
  contract: { name: string };
  approval_required: true;
}
interface BusinessScenario {
  scenario: string;
  fixture: 'checkout' | 'wallet';
  observation: string;
  operator: string;
  expected: number;
}
interface Evidence {
  fault_type: string | null;
  fault_hits: number;
  response_count: number;
  connection_errors: number;
  cleanup_failed: boolean;
  fixture_reachable_after_fault: boolean | null;
  response_timeouts: number;
  assertions: { rule_index: number; observed_value: number | null; result: { verdict: string; reason: string } }[];
}
type View = 'Overview' | 'Experiment Studio' | 'Contract Studio' | 'Failure Explorer' | 'Run History';
const API = '/api/v1';

@Component({
  selector: 'app-root',
  imports: [DatePipe, JsonPipe, FormsModule, MatButtonModule],
  templateUrl: './app.html',
  styleUrl: './app.scss',
})
export class App implements OnInit, OnDestroy {
  private readonly http = inject(HttpClient);
  private stream?: EventSource;

  readonly pages: View[] = ['Overview', 'Experiment Studio', 'Contract Studio', 'Failure Explorer', 'Run History'];
  readonly view = signal<View>('Overview');
  readonly projects = signal<Project[]>([]);
  readonly projectId = signal('');
  readonly project = computed(() => this.projects().find(project => project.id === this.projectId()));
  readonly assistantEnabled = signal(false);
  readonly proposal = signal<Proposal | null>(null);
  objective = '';
  readonly businessScenarios = signal<BusinessScenario[]>([]);
  readonly experiments = signal<Definition[]>([]);
  readonly contracts = signal<Definition[]>([]);
  readonly runs = signal<Run[]>([]);
  readonly selected = signal<Run | null>(null);
  readonly evidence = signal<Evidence | null>(null);
  readonly busy = signal(false);
  readonly error = signal('');
  readonly notice = signal('');
  readonly disconnected = signal(false);
  readonly matrixPreview = signal<{ name: string }[]>([]);
  readonly matrixModes = [
    ['control', 'Control'], ['missing_field', 'Missing field'], ['changed_type', 'Changed type'],
    ['malformed_json', 'Malformed JSON'], ['http_error', 'HTTP 503'], ['latency', 'Latency'],
    ['timeout', 'Timeout'], ['reset', 'TCP reset'],
  ];
  readonly selectedModes = signal<string[]>(['control', 'missing_field']);
  matrixLevels = '1, 4';
  matrixSeed = 42;
  matrixLimit = 12;
  readonly dark = signal(localStorage.getItem('crashlab-theme') !== 'light');

  businessScenario = '';
  seededDefect = false;
  projectName = '';
  experimentName = '';
  seed = 42;
  concurrency = 1;
  fault = '';
  duration = 100;

  changeFault(fault: string): void {
    this.fault = fault;
    this.duration = fault === 'timeout' ? 1000 : 100;
  }
  contractName = '';
  rules = [{ observation: 'stock', operator: 'ge', expected: 0 }];
  experimentId = '';
  contractId = '';

  private readonly restoreLocation = (): void => {
    const params = new URLSearchParams(window.location.search);
    const requestedView = this.pages.find(page => page === params.get('view')) ?? 'Overview';
    const requestedProject = params.get('project') ?? '';
    this.view.set(requestedView);
    const projectId = this.projects().some(project => project.id === requestedProject)
      ? requestedProject
      : this.projects()[0]?.id ?? '';
    void this.action(async () => this.selectProject(projectId));
  };

  ngOnInit(): void { void this.action(async () => {
    this.projects.set(await this.get<Project[]>(API + '/projects'));
    const params = new URLSearchParams(window.location.search);
    const requestedView = this.pages.find(page => page === params.get('view')) ?? 'Overview';
    const requestedProject = params.get('project') ?? '';
    this.view.set(requestedView);
    const projectId = this.projects().some(project => project.id === requestedProject)
      ? requestedProject
      : this.projects()[0]?.id ?? '';
    await this.selectProject(projectId);
    window.addEventListener('popstate', this.restoreLocation);
  }); }

  ngOnDestroy(): void {
    this.stream?.close();
    window.removeEventListener('popstate', this.restoreLocation);
  }

  toggleTheme(): void {
    this.dark.update(value => !value);
    localStorage.setItem('crashlab-theme', this.dark() ? 'dark' : 'light');
  }

  open(view: View): void {
    this.view.set(view);
    this.notice.set('');
    this.syncLocation(true);
  }

  private syncLocation(push: boolean): void {
    const url = new URL(window.location.href);
    url.searchParams.set('view', this.view());
    if (this.projectId()) url.searchParams.set('project', this.projectId());
    else url.searchParams.delete('project');
    window.history[push ? 'pushState' : 'replaceState']({}, '', url);
  }

  async selectProject(id: string, pushHistory = false): Promise<void> {
    this.stream?.close();
    this.selected.set(null);
    this.evidence.set(null);
    this.projectId.set(id);
    this.syncLocation(pushHistory);
    this.experiments.set([]);
    this.businessScenarios.set([]);
    this.assistantEnabled.set(false);
    this.proposal.set(null);
    this.objective = '';
    this.businessScenario = '';
    this.seededDefect = false;
    this.contracts.set([]);
    this.runs.set([]);
    this.matrixPreview.set([]);
    this.experimentId = '';
    this.contractId = '';
    if (!id) return;
    const url = this.projectUrl();
    const [experiments, contracts, runs, scenarios, assistant] = await Promise.all([
      this.get<Definition[]>(url + '/experiments'),
      this.get<Definition[]>(url + '/contracts'),
      this.get<Run[]>(url + '/runs'),
      this.get<BusinessScenario[]>(url + '/business-scenarios'),
      this.get<{ enabled: boolean }>(url + '/assistant'),
    ]);
    if (id !== this.projectId()) return;
    this.experiments.set(experiments);
    this.contracts.set(contracts);
    this.runs.set(runs);
    this.businessScenarios.set(scenarios);
    this.assistantEnabled.set(assistant.enabled);
    this.businessScenario = scenarios[0]?.scenario ?? '';
    this.experimentId = experiments[0]?.id ?? '';
    this.contractId = contracts[0]?.id ?? '';
  }

  switchProject(id: string): void { void this.action(() => this.selectProject(id, true)); }

  createProject(): void { void this.action(async () => {
    const project = await this.post<Project>(API + '/projects', { name: this.projectName });
    this.projects.update(projects => [...projects, project]);
    this.projectName = '';
    await this.selectProject(project.id);
  }); }

  startGuidedExperiment(): void { void this.action(async () => {
    let project = this.project();
    if (!project) {
      this.notice.set('Step 1 of 4 · Creating your isolated project…');
      project = await this.post<Project>(API + '/projects', { name: 'My first CrashLab project' });
      this.projects.update(projects => [...projects, project!]);
      await this.selectProject(project.id);
    }

    const projectUrl = API + '/projects/' + project.id;
    this.notice.set('Step 2 of 4 · Preparing a simple business contract…');
    let contract = this.contracts().find(item => item.document.name === 'First experiment contract');
    if (!contract) {
      contract = await this.post<Definition>(projectUrl + '/contracts', {
        name: 'First experiment contract',
        rules: [{ name: 'Compatible responses', observation: 'compatible_responses', operator: 'eq', expected: 1 }],
      });
      this.contracts.update(items => [...items, contract!]);
    }
    this.contractId = contract.id;

    this.notice.set('Step 3 of 4 · Preparing a controlled missing-field failure…');
    let experiment = this.experiments().find(item => item.document.name === 'First controlled failure');
    if (!experiment) {
      experiment = await this.post<Definition>(projectUrl + '/experiments', {
        name: 'First controlled failure',
        fixture: 'checkout',
        seed: 42,
        concurrency: 1,
        faults: [{ target: 'checkout', type: 'missing_field', duration_ms: 100 }],
      });
      this.experiments.update(items => [...items, experiment!]);
    }
    this.experimentId = experiment.id;

    this.notice.set('Step 4 of 4 · Running the experiment and collecting evidence…');
    const run = await this.post<Run>(projectUrl + '/experiments/' + experiment.id + '/runs', {
      contract_id: contract.id,
    });
    this.runs.update(items => [run, ...items]);
    this.open('Run History');
    await this.selectRun(run.id);
    this.notice.set('Your first experiment is running. Its timeline and contract evidence will appear here.');
  }); }

  saveExperiment(): void { void this.action(async () => {
    const body = {
      name: this.experimentName, fixture: 'checkout', seed: this.seed, concurrency: this.concurrency,
      faults: this.fault ? [{ target: 'checkout', type: this.fault, duration_ms: this.duration }] : [],
    };
    await this.post(API + '/experiments/validate', body);
    const definition = await this.post<Definition>(this.projectUrl() + '/experiments', body);
    this.experiments.update(items => [...items, definition]);
    this.experimentId = definition.id;
    this.experimentName = '';
    this.notice.set('Experiment saved.');
  }); }

  addRule(): void {
    if (this.rules.length < 32) this.rules.push({ observation: 'stock', operator: 'ge', expected: 0 });
  }

  removeRule(index: number): void {
    if (this.rules.length > 1) this.rules.splice(index, 1);
  }

  saveContract(): void { void this.action(async () => {
    const definition = await this.post<Definition>(this.projectUrl() + '/contracts', {
      name: this.contractName,
      rules: this.rules.map(rule => ({ name: rule.observation, ...rule })),
    });
    this.contracts.update(items => [...items, definition]);
    this.contractId = definition.id;
    this.contractName = '';
    this.notice.set('Contract saved.');
  }); }

  queue(): void { void this.action(async () => {
    const run = await this.post<Run>(this.projectUrl() + '/experiments/' + this.experimentId + '/runs', {
      contract_id: this.contractId,
    });
    this.runs.update(runs => [run, ...runs]);
    this.open('Run History');
    await this.selectRun(run.id);
  }); }

  propose(): void { void this.action(async () => {
    this.proposal.set(null);
    const proposal = await this.post<Proposal>(this.projectUrl() + '/assistant/propose', { objective: this.objective });
    this.proposal.set(proposal);
  }); }

  saveProposal(): void { void this.action(async () => {
    const proposal = this.proposal();
    if (!proposal) return;
    const ids = await this.post<{ experiment_id: string; contract_id: string }>(
      this.projectUrl() + '/assistant/approve', proposal,
    );
    await this.selectProject(this.projectId());
    this.experimentId = ids.experiment_id;
    this.contractId = ids.contract_id;
    this.notice.set('Proposal saved. Queue the approved definitions when ready.');
  }); }

  queueBusiness(): void { void this.action(async () => {
    const id = this.businessScenario;
    const run = await this.post<Run>(this.projectUrl() + '/business-scenarios/' + id + '/runs', {
      seeded_defect: this.seededDefect,
    });
    await this.selectProject(this.projectId());
    this.open('Run History');
    await this.selectRun(run.id);
  }); }

  formatScenario(id: string): string {
    return id.replaceAll('_', ' ').replace(/^./, first => first.toUpperCase());
  }

  toggleMode(mode: string, checked: boolean): void {
    this.selectedModes.update(modes => checked ? [...modes, mode] : modes.filter(item => item !== mode));
  }

  explore(queue: boolean): void { void this.action(async () => {
    const body = {
      seed: this.matrixSeed,
      concurrency_levels: this.matrixLevels.split(',').map(level => Number(level.trim())),
      faults: this.selectedModes(),
      max_scenarios: this.matrixLimit,
    };
    const url = this.projectUrl() + '/explorations';
    if (!queue) {
      this.matrixPreview.set(await this.post<{ name: string }[]>(url + '/preview', body));
      return;
    }
    const runs = await this.post<Run[]>(url, { ...body, contract_id: this.contractId });
    await this.selectProject(this.projectId());
    this.open('Run History');
    this.notice.set(runs.length + ' exploration runs queued.');
    if (runs.length) await this.selectRun(runs[0].id);
  }); }

  showRun(id: string): void { void this.action(() => this.selectRun(id)); }

  cancel(): void { void this.action(async () => {
    const run = this.selected();
    if (!run) return;
    await this.post(this.projectUrl() + '/runs/' + run.id + '/cancel', {});
    await this.selectRun(run.id);
  }); }

  downloadCapsule(): void { void this.action(async () => {
    const run = this.selected();
    if (!run) return;
    const capsule = await this.get<object>(this.projectUrl() + '/runs/' + run.id + '/capsule');
    const url = URL.createObjectURL(new Blob([JSON.stringify(capsule, null, 2)], { type: 'application/json' }));
    const link = document.createElement('a');
    link.href = url;
    link.download = 'crashlab-' + run.id + '.json';
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }); }

  importCapsule(event: Event): void {
    const input = event.target as HTMLInputElement;
    const file = input.files?.item(0);
    input.value = '';
    if (!file) return;
    void this.action(async () => {
      if (file.size > 16384) throw new Error('Capsule must be 16 KiB or smaller.');
      const result = await this.post<{ experiment_id: string; contract_id: string }>(
        this.projectUrl() + '/capsules/import', JSON.parse(await file.text()),
      );
      await this.selectProject(this.projectId());
      this.experimentId = result.experiment_id;
      this.contractId = result.contract_id;
      this.open('Experiment Studio');
      this.notice.set('Capsule imported. Review the selected experiment and contract, then queue a replay.');
    });
  }

  experimentLabel(id: string): string {
    return this.experiments().find(experiment => experiment.id === id)?.document.name ?? id.slice(0, 8);
  }

  isActive(run: Run): boolean { return run.status === 'queued' || run.status === 'running'; }

  private async selectRun(id: string): Promise<void> {
    this.stream?.close();
    this.disconnected.set(false);
    this.evidence.set(null);
    const url = this.projectUrl() + '/runs/' + id;
    const run = await this.get<Run>(url);
    this.updateRun(run);
    if (!this.isActive(run)) {
      this.evidence.set(await this.get<Evidence | null>(url + '/evidence'));
      return;
    }
    const stream = new EventSource(url + '/events');
    this.stream = stream;
    stream.onopen = () => this.disconnected.set(false);
    stream.onerror = () => this.disconnected.set(true);
    stream.addEventListener('running', event => this.updateRun({
      ...run, status: 'running', started_at: JSON.parse(event.data),
    }));
    stream.addEventListener('finished', event => {
      stream.close();
      this.updateRun(JSON.parse(event.data));
      void this.get<Evidence | null>(url + '/evidence').then(evidence => {
        if (this.selected()?.id === id) this.evidence.set(evidence);
      }).catch(() => this.error.set('The run finished, but its evidence could not be loaded.'));
    });
  }

  private updateRun(run: Run): void {
    this.selected.set(run);
    this.runs.update(runs => runs.map(previous => previous.id === run.id ? run : previous));
  }

  private projectUrl(): string { return API + '/projects/' + this.projectId(); }
  private get<T>(url: string): Promise<T> { return firstValueFrom(this.http.get<T>(url)); }
  private post<T>(url: string, body: unknown): Promise<T> { return firstValueFrom(this.http.post<T>(url, body)); }

  private async action(work: () => Promise<void>): Promise<void> {
    this.busy.set(true);
    this.error.set('');
    this.notice.set('');
    try {
      await work();
    } catch (error) {
      const detail: unknown = error instanceof HttpErrorResponse ? error.error?.detail : null;
      this.error.set(typeof detail === 'string' ? detail : error instanceof HttpErrorResponse
        ? (error.status ? 'Request failed. Check the submitted values and try again.' : 'Cannot reach the CrashLab API.')
        : error instanceof Error ? error.message : 'Something went wrong.');
    } finally {
      this.busy.set(false);
    }
  }
}
