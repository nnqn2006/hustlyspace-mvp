import React, { useEffect, useMemo, useState } from 'react';
import PersonalizedRecommendations from './components/PersonalizedRecommendations';
import StudentPortfolioPage from './components/StudentPortfolioPage';
import { isSupabaseConfigured, signUpWithSupabase, signInWithSupabase, getCurrentSupabaseUser, signOutSupabase } from './lib/supabaseAuth';
import { studentPortfolioApi } from './api/studentPortfolio';
import { preparationApi } from './api/preparation';
import {
  Rocket, Search, Bell, ChevronDown, ChevronRight, ArrowRight, ArrowLeft,
  CalendarDays, MapPin, Clock3, Bookmark, BookmarkCheck, SlidersHorizontal,
  Sparkles, Check, ExternalLink, ShieldCheck, GraduationCap, Lightbulb,
  TrendingUp, CheckCircle2, AlertCircle, Info, Menu, X, Home, FolderKanban,
  Activity, LogOut, Users, Target, BookOpenCheck, CircleHelp, Plus,
  CalendarCheck, Star
} from 'lucide-react';

// All competition records and season figures below are deliberately labelled demo data.
const competitions = [
  {
    id: 'comp-01', title: 'Vietnam Business Case Challenge', organizer: 'Hustly Demo Organizer',
    category: 'Business & Economics', type: 'Case Competition', location: 'Ho Chi Minh City',
    deadline: '12 Jan 2027', daysLeft: 25, team: '3–4 members', eligibility: 'University students',
    experience: 'Beginner–Intermediate', status: 'Open', hostType: 'Student Organization / University',
    featured: true, seasonDataStatus: 'illustrative',
    description: 'A student business case challenge focused on structured problem solving, market understanding and practical strategic recommendations.',
    skills: ['Problem Structuring', 'Market Research', 'Strategic Thinking', 'Financial Modeling', 'Presentation'],
    seasons: [
      { year: '2025', registered: 320, valid: 286, round2: 96, finalists: 16 },
      { year: '2026', registered: 410, valid: 372, round2: 112, finalists: 18 }
    ],
    rubric: [ ['Problem Analysis', 25], ['Market Research', 20], ['Strategic Recommendation', 25], ['Financial Feasibility', 15], ['Presentation', 15] ],
    officialUrl: null
  },
  {
    id: 'comp-02', title: 'Student AI Innovation Hackathon', organizer: 'Hustly Demo Organizer',
    category: 'Technology & Engineering', type: 'Hackathon', location: 'Online',
    deadline: '20 Jan 2027', daysLeft: 33, team: '2–4 members', eligibility: 'University students',
    experience: 'Beginner–Advanced', status: 'Open', hostType: 'Company / Corporate',
    featured: true, seasonDataStatus: 'not-disclosed',
    description: 'A collaborative innovation challenge where students identify a meaningful problem and build a technology-enabled prototype.',
    skills: ['Problem Solving', 'Programming', 'Product Thinking', 'Data Analysis', 'Pitching'],
    seasons: [],
    rubric: [ ['Problem Relevance', 20], ['Technical Execution', 30], ['Innovation', 20], ['User Impact', 15], ['Pitch & Demo', 15] ],
    officialUrl: null
  },
  {
    id: 'comp-03', title: 'Green Solutions Pitch Competition', organizer: 'Hustly Demo Organizer',
    category: 'Science & Research', type: 'Pitch / Startup', location: 'Hanoi / Online',
    deadline: '02 Feb 2027', daysLeft: 46, team: '2–5 members', eligibility: 'University students',
    experience: 'Beginner', status: 'Open', hostType: 'Student Organization / University',
    featured: false, seasonDataStatus: 'not-disclosed',
    description: 'A pitching opportunity for student teams developing practical ideas for sustainability and environmental challenges.',
    skills: ['Research', 'Sustainability', 'Business Model', 'Presentation', 'Impact Assessment'],
    seasons: [],
    rubric: [ ['Problem & Impact', 25], ['Innovation', 25], ['Feasibility', 25], ['Communication', 25] ],
    officialUrl: null
  },
  {
    id: 'comp-04', title: 'Student Data Analytics Challenge', organizer: 'Hustly Demo Organizer',
    category: 'Technology & Engineering', type: 'Case Competition', location: 'Online',
    deadline: '10 Feb 2027', daysLeft: 54, team: '2–3 members', eligibility: 'University students',
    experience: 'Intermediate', status: 'Open', hostType: 'Company / Corporate',
    featured: true, seasonDataStatus: 'illustrative',
    description: 'A data-driven challenge that asks participants to translate a dataset into insights and actionable recommendations.',
    skills: ['SQL', 'Data Analysis', 'Data Visualization', 'Critical Thinking', 'Storytelling'],
    seasons: [{ year: '2026', registered: 180, valid: 154, round2: 52, finalists: 12 }],
    rubric: [ ['Analytical Approach', 25], ['Data Accuracy', 25], ['Insight Quality', 25], ['Communication', 25] ],
    officialUrl: null
  },
  {
    id: 'comp-05', title: 'Emerging Leaders Research Forum', organizer: 'Hustly Demo Organizer',
    category: 'Policy & Society', type: 'Research / Paper', location: 'Online',
    deadline: '18 Feb 2027', daysLeft: 62, team: 'Individual', eligibility: 'University students',
    experience: 'Beginner–Intermediate', status: 'Open', hostType: 'Student Organization / University',
    featured: false, seasonDataStatus: 'not-disclosed',
    description: 'A research-oriented forum for students to examine an emerging social or economic issue and communicate evidence-based findings.',
    skills: ['Academic Research', 'Writing', 'Critical Thinking', 'Referencing'],
    seasons: [],
    rubric: [ ['Research Question', 20], ['Evidence & Method', 35], ['Analysis', 25], ['Writing Quality', 20] ],
    officialUrl: null
  }
];

const skillCatalog = [
  'Problem Structuring','Market Research','Strategic Thinking','Financial Modeling','Presentation',
  'Python','SQL','Data Analysis','Data Visualization','Programming','Product Thinking',
  'Business Model','Academic Research','Writing','Critical Thinking','Communication','Pitching',
  'Project Management','Design Thinking','Sustainability'
];

const initialProfile = {
  name: 'Alex Nguyen', email: 'alex.nguyen@example.com', university: 'University of Economics and Law',
  major: 'Management Information Systems', year: 'Year 3', location: 'Ho Chi Minh City',
  interests: ['Business & Economics', 'Technology & Engineering'],
  skills: [
    { name: 'Data Analysis', level: 'Intermediate', evidence: 'Self-assessed' },
    { name: 'SQL', level: 'Intermediate', evidence: 'Self-assessed' },
    { name: 'Presentation', level: 'Intermediate', evidence: 'Self-assessed' },
    { name: 'Python', level: 'Beginner', evidence: 'Self-assessed' }
  ],
  experience: 'Participated in 1–2 competitions', goals: ['Build my portfolio','Challenge myself'],
  hours: '6–8 hours/week', preferred: 'Team-based', challenge: 'Best fit', complete: true
};

const levelRank = { Beginner: 1, Basic: 2, Intermediate: 3, Advanced: 4 };
const clamp = (n,min,max) => Math.max(min, Math.min(max,n));
const normalize = value => (value || '').toLowerCase().replace(/[^a-z0-9]+/g,' ').trim();

function scoreCompetition(profile, competition) {
  if (!profile) return { score: 0, eligibility: 'Needs profile', skill: 0, interest: 0, experience: 0, readiness: 0, reasons: [] };
  const skills = (profile.skills || []).map(s => typeof s === 'string' ? s : s.name);
  const skillMatches = competition.skills.filter(required => skills.some(owned => normalize(owned).includes(normalize(required)) || normalize(required).includes(normalize(owned))));
  const skill = Math.round((skillMatches.length / Math.max(competition.skills.length,1)) * 100);
  const interest = (profile.interests || []).some(i => normalize(competition.category).includes(normalize(i).split(' ')[0]) || normalize(i).includes(normalize(competition.category).split(' ')[0])) ? 90 : 62;
  const experience = /beginner/i.test(competition.experience) ? 92 : /intermediate/i.test(competition.experience) ? (profile.experience === 'No competition experience' ? 45 : 78) : (profile.experience === 'Participated in 3+ competitions' ? 90 : 58);
  const hours = Number.parseInt(profile.hours || '4',10) || 4;
  const readiness = clamp(55 + (hours - 4) * 5 - Math.max(0, competition.daysLeft < 14 ? 20 : competition.daysLeft < 28 ? 8 : 0), 30, 95);
  const score = Math.round(skill * .35 + interest * .25 + experience * .2 + readiness * .2);
  const reasons = [];
  if (skillMatches.length) reasons.push(`Your ${skillMatches.slice(0,2).join(' and ')} experience connects with the competition requirements.`);
  if (interest >= 80) reasons.push('The competition category aligns with your stated interests.');
  if (experience >= 75) reasons.push('The published experience requirement appears suitable for your current stage.');
  if (readiness < 60) reasons.push('The deadline is approaching or your available preparation time is limited.');
  return { score, eligibility: 'Needs verification against official rules', skill, interest, experience, readiness, reasons: reasons.slice(0,3) };
}

function readSavedProfile() {
  try {
    const raw = window.localStorage.getItem('hustlyspace.profile');
    if (!raw) return null;
    const parsed = JSON.parse(raw);
    return parsed && typeof parsed === 'object' ? parsed : null;
  } catch (error) {
    console.warn('Could not read the saved Hustlyspace profile:', error);
    return null;
  }
}

function readSavedState(key, fallback) {
  try {
    const raw = window.localStorage.getItem(key);
    if (!raw) return fallback;
    const parsed = JSON.parse(raw);
    return parsed ?? fallback;
  } catch (error) {
    console.warn(`Could not read ${key}:`, error);
    return fallback;
  }
}

function writeSavedState(key, value) {
  try {
    window.localStorage.setItem(key, JSON.stringify(value));
  } catch (error) {
    console.warn(`Could not save ${key}:`, error);
  }
}

function getProfileCompleteness(profile) {
  if (!profile) return 0;
  const checks = [
    Boolean(profile.name), Boolean(profile.university), Boolean(profile.major),
    Boolean(profile.bio || profile.tagline), Array.isArray(profile.skills) && profile.skills.length > 0,
    Array.isArray(profile.interests) && profile.interests.length > 0,
    Boolean(profile.cvUrl || profile.projects?.length || profile.competitionRecords?.length)
  ];
  return Math.round(checks.filter(Boolean).length / checks.length * 100);
}

function App() {
  const [profile, setProfile] = useState(null);
  const [screen, setScreen] = useState('landing');
  const [authMode, setAuthMode] = useState('signup');
  const [authReady, setAuthReady] = useState(false);
  const [selectedId, setSelectedId] = useState(competitions[0].id);
  const [savedIds, setSavedIds] = useState(() => readSavedState('hustlyspace.savedCompetitions', []));
  const [preparingIds, setPreparingIds] = useState(() => readSavedState('hustlyspace.preparingCompetitions', []));
  const [tasksDone, setTasksDone] = useState(() => readSavedState('hustlyspace.preparationProgress', {}));
  const [notice, setNotice] = useState('');
  const [teamCompetitionId, setTeamCompetitionId] = useState(competitions[0].id);

  const selectedCompetition = competitions.find(c => c.id === selectedId) || competitions[0];
  const selectedMatch = scoreCompetition(profile, selectedCompetition);

  useEffect(() => {
    let active = true;
    const restore = async () => {
      if (!isSupabaseConfigured()) {
        if (active) setAuthReady(true);
        return;
      }
      try {
        const user = await getCurrentSupabaseUser();
        if (!active) return;
        if (!user) {
          setProfile(null);
          setScreen('landing');
          return;
        }
        try {
          const snapshot = await studentPortfolioApi.getSnapshot(user.email || '');
          if (!active) return;
          setProfile(snapshot);
          setScreen('home');
        } catch (error) {
          if (!active) return;
          if (error.status === 404) {
            const displayName = user.user_metadata?.display_name || user.user_metadata?.full_name || user.email?.split('@')[0] || '';
            setProfile({ name: displayName, email: user.email || '', university: '', major: '', year: 'Year 1', location: '', interests: [], skills: [], experience: 'No competition experience', goals: [], hours: '4–6 hours/week', preferred: 'Team-based', challenge: 'Best fit', complete: false });
            setScreen('profile-wizard');
          } else {
            setNotice(error.message || 'Could not load your student profile.');
            setScreen('landing');
          }
        }
      } catch (error) {
        if (active) {
          setProfile(null);
          setScreen('landing');
          setNotice(error.message || 'Could not restore your session. Please log in again.');
        }
      } finally {
        if (active) setAuthReady(true);
      }
    };
    restore();
    return () => { active = false; };
  }, []);

  const persistProfile = nextProfile => setProfile(nextProfile);
  const navigate = (next) => { setScreen(next); setNotice(''); window.scrollTo({ top: 0, behavior: 'smooth' }); };
  const openDetail = id => { setSelectedId(id); navigate('competition-detail'); };
  const toggleSave = id => {
    const next = savedIds.includes(id) ? savedIds.filter(x => x !== id) : [...savedIds, id];
    setSavedIds(next);
    writeSavedState('hustlyspace.savedCompetitions', next);
  };
  const startPreparation = id => {
    setSelectedId(id);
    const nextSaved = savedIds.includes(id) ? savedIds : [...savedIds, id];
    const nextPreparing = preparingIds.includes(id) ? preparingIds : [...preparingIds, id];
    setSavedIds(nextSaved);
    setPreparingIds(nextPreparing);
    writeSavedState('hustlyspace.savedCompetitions', nextSaved);
    writeSavedState('hustlyspace.preparingCompetitions', nextPreparing);
    navigate('readiness');
  };
  const togglePreparationTask = (competitionId, taskIndex) => {
    const current = tasksDone[competitionId] || [];
    const nextForCompetition = current.includes(taskIndex)
      ? current.filter(index => index !== taskIndex)
      : [...current, taskIndex];
    const next = { ...tasksDone, [competitionId]: nextForCompetition };
    setTasksDone(next);
    writeSavedState('hustlyspace.preparationProgress', next);
  };
  const goRegister = competition => {
    if (competition.officialUrl) window.open(competition.officialUrl,'_blank','noopener,noreferrer');
    else setNotice('The official registration URL is not configured in this demo. Registration remains on the organizer website.');
  };

  const finishAuth = async (mode, email, fullName, password) => {
    if (mode === 'signup') {
      const result = await signUpWithSupabase(email, password, fullName);
      if (result.confirmationRequired) return { confirmationRequired: true };
      const user = await getCurrentSupabaseUser();
      setProfile({ name: fullName.trim(), email, university: '', major: '', year: 'Year 1', location: '', interests: [], skills: [], experience: 'No competition experience', goals: [], hours: '4–6 hours/week', preferred: 'Team-based', challenge: 'Best fit', complete: false });
      navigate('profile-wizard');
      return { confirmationRequired: false };
    }
    await signInWithSupabase(email, password);
    const user = await getCurrentSupabaseUser();
    try {
      const snapshot = await studentPortfolioApi.getSnapshot(email);
      persistProfile(snapshot);
      navigate('home');
      setNotice('Welcome back. Your account and student portfolio have been loaded.');
    } catch (error) {
      if (error.status !== 404) throw error;
      const displayName = user?.user_metadata?.display_name || user?.user_metadata?.full_name || email.split('@')[0];
      setProfile({ name: displayName, email, university: '', major: '', year: 'Year 1', location: '', interests: [], skills: [], experience: 'No competition experience', goals: [], hours: '4–6 hours/week', preferred: 'Team-based', challenge: 'Best fit', complete: false });
      navigate('profile-wizard');
    }
    return { confirmationRequired: false };
  };

  const finishProfile = async data => {
    const studyYear = Number.parseInt(String(data.year || '').replace(/\D/g, ''), 10);
    const hourNumbers = (String(data.hours || '').match(/\d+/g) || []).map(Number);
    const availableHours = hourNumbers.length > 1 ? Math.round((hourNumbers[0] + hourNumbers[1]) / 2) : hourNumbers[0] || 6;
    const levelMap = { Beginner: 1, Basic: 2, Intermediate: 3, Advanced: 4 };
    const challengeMap = { 'Beginner-friendly': 'beginner', 'Best fit': 'intermediate', 'Stretch challenge': 'advanced', 'Show me all levels': 'open' };
    const preferredTeamFormat = data.preferred === 'Individual' ? 'individual' : data.preferred === 'Either' ? 'either' : 'team';
    const result = await studentPortfolioApi.completeOnboarding({
      display_name: data.name.trim(),
      university: data.university.trim(),
      major: data.major.trim(),
      study_year: studyYear >= 1 && studyYear <= 8 ? studyYear : null,
      province: data.location || null,
      interests: data.interests || [],
      skills: (data.skills || []).map(skill => ({ skill_name: skill.name, self_assessed_level: levelMap[skill.level] || 1 })),
      goals: data.goals || [],
      experience_summary: data.experience || null,
      available_hours_per_week: Math.min(80, Math.max(0, availableHours)),
      preferred_team_format: preferredTeamFormat,
      challenge_preference: challengeMap[data.challenge] || 'open',
    });
    const snapshot = await studentPortfolioApi.getSnapshot(data.email || '');
    persistProfile(snapshot);
    navigate('home');
    if (result.unmatched_skills?.length) {
      setNotice(`Profile saved. These skills need taxonomy mapping before they can be used in matching: ${result.unmatched_skills.join(', ')}.`);
    } else {
      setNotice('Your onboarding profile has been saved to your Hustlyspace account.');
    }
  };

  const logout = async () => {
    try { await signOutSupabase(); } finally {
      persistProfile(null);
      window.localStorage.removeItem('hustlyspace.profile');
      navigate('landing');
    }
  };
  const onNav = destination => navigate(destination);

  if (!authReady) return <div className="app-shell"><main className="auth-shell"><section className="auth-card"><div className="auth-form-wrap"><Brand onClick={() => {}}/><p>Restoring your Hustlyspace session…</p></div></section></main></div>;

  return <div className="app-shell">
    {screen === 'landing' ? (
      <PublicLanding onSignup={() => { setAuthMode('signup'); navigate('auth'); }} onLogin={() => { setAuthMode('login'); navigate('auth'); }} onExplore={() => { setAuthMode('signup'); navigate('auth'); }} />
    ) : screen === 'auth' ? (
      <AuthPage mode={authMode} setMode={setAuthMode} onBack={() => navigate('landing')} onComplete={finishAuth} />
    ) : screen === 'profile-wizard' ? (
      <ProfileWizard initial={profile} onComplete={finishProfile} onBack={() => navigate('auth')} />
    ) : (
      <>
        <AppHeader screen={screen} profile={profile} onNavigate={onNav} onLogout={logout} onEditProfile={() => navigate('profile')} />
        {screen === 'home' && <HomePage profile={profile} savedIds={savedIds} onOpen={openDetail} onSave={toggleSave} onProfile={() => navigate('profile')} />}
        {screen === 'competition-detail' && <CompetitionDetail competition={selectedCompetition} profile={profile} match={selectedMatch} saved={savedIds.includes(selectedId)} onToggleSave={toggleSave} onPrepare={() => startPreparation(selectedId)} onRegister={() => goRegister(selectedCompetition)} onTeam={() => { setTeamCompetitionId(selectedId); navigate('team-pool'); }} onBack={() => navigate('home')} />}
        {screen === 'readiness' && <ReadinessPage competition={selectedCompetition} profile={profile} tasksDone={tasksDone[selectedId] || []} onToggleTask={idx => togglePreparationTask(selectedId, idx)} onUpdateProfile={() => navigate('profile')} onRegister={() => goRegister(selectedCompetition)} onTeam={() => { setTeamCompetitionId(selectedId); navigate('team-pool'); }} onBack={() => navigate('competition-detail')} />}
        {screen === 'projects' && <ProjectsPage />}
        {screen === 'activities' && <ActivitiesPage savedIds={savedIds} preparingIds={preparingIds} tasksDone={tasksDone} onOpen={openDetail} onResume={id => { setSelectedId(id); navigate('readiness'); }} />}
        {screen === 'profile' && <StudentPortfolioPage legacyProfile={profile} onProfileUpdated={p => persistProfile(p)} />}
        {screen === 'team-pool' && <TeamPoolPage competition={competitions.find(c=>c.id===teamCompetitionId) || selectedCompetition} onBack={() => navigate('competition-detail')} />}
        {notice && <div className="toast" role="status"><Info size={15}/>{notice}<button onClick={() => setNotice('')} aria-label="Dismiss"><X size={14}/></button></div>}
        <AppFooter onNavigate={onNav} />
      </>
    )}
  </div>;
}
function Pill({ tone = 'default', children }) {
  const className = tone === 'default' ? 'pill' : `pill ${tone}`;
  return <span className={className}>{children}</span>;
}

function Brand({ onClick }) {
  return <button className="brand" onClick={onClick} aria-label="Go to Hustlyspace home"><span className="brand-mark"><Rocket size={18}/></span><span className="brand-word">hustly<span>space</span></span></button>;
}

function PublicLanding({ onSignup, onLogin, onExplore }) {
  return <div className="public-shell">
    <header className="public-header"><div className="public-header-inner"><Brand onClick={() => window.scrollTo({top:0,behavior:'smooth'})}/><nav><a href="#opportunities">Opportunities</a><a href="#how-it-works">How it works</a><a href="#community">Community</a></nav><div className="public-actions"><button className="ghost-btn" onClick={onLogin}>Log in</button><button className="btn btn-coral" onClick={onSignup}>Sign up <ArrowRight size={15}/></button></div><button className="mobile-nav-icon" onClick={onExplore}><Menu size={20}/></button></div></header>
    <main>
      <section className="public-hero">
        <div className="public-hero-inner">
          <div className="hero-copy"><div className="eyebrow"><span className="eyebrow-dot"/> YOUR NEXT OPPORTUNITY STARTS HERE</div><h1>Find your people.<br/><em>Build your future.</em></h1><p>Discover competitions, connect with teammates and find your next opportunity to grow — all in one place.</p><div className="hero-buttons"><button className="btn btn-coral" onClick={onSignup}>Explore opportunities <ArrowRight size={16}/></button><button className="btn btn-outline-light" onClick={onLogin}>I already have an account</button></div><div className="hero-proof"><span><CheckCircle2 size={14}/> Discover competitions</span><span><CheckCircle2 size={14}/> Find teammates</span><span><CheckCircle2 size={14}/> Prepare with purpose</span></div></div>
          <div className="hero-rocket-wrap"><div className="orbit orbit-one"/><div className="orbit orbit-two"/><span className="star star-1">✦</span><span className="star star-2">✧</span><span className="star star-3">✦</span><img src="/assets/hustly-rocket.png" alt="Pixel art rocket illustration from the HACK@HUSTLY booklet"/><div className="rocket-label"><Rocket size={13}/> READY FOR YOUR NEXT CHALLENGE?</div></div>
        </div>
        <div className="hero-bottom"><span>DISCOVER</span><i/><span>CONNECT</span><i/><span>PREPARE</span><i/><span>COMPETE</span></div>
      </section>
      <section className="public-stats"><div><b>One place</b><span>for competition opportunities</span></div><div><b>One profile</b><span>for your skills and experience</span></div><div><b>One journey</b><span>from discovery to preparation</span></div></section>
      <section className="public-section" id="opportunities"><div className="section-kicker">EXPLORE WHAT'S POSSIBLE</div><h2>Your next step could start with a challenge.</h2><p className="section-lead">Find opportunities that match what you know today — and what you want to learn next.</p><div className="public-feature-grid"><FeatureCard icon={<Search size={20}/>} title="Discover competitions" text="Explore opportunities across business, technology, research, design and more."/><FeatureCard icon={<Users size={20}/>} title="Find your teammates" text="Connect with people who share your ambition and complement your skills."/><FeatureCard icon={<Target size={20}/>} title="Understand your fit" text="Review competition requirements and see how an opportunity aligns with your profile."/></div></section>
      <section className="public-section how-section" id="how-it-works"><div className="section-kicker">YOUR JOURNEY</div><h2>From first discovery to ready to compete.</h2><div className="journey-strip"><div><span>01</span><b>Discover</b><p>Find competitions and understand the opportunity.</p></div><div><span>02</span><b>Evaluate</b><p>Compare requirements with your skills and goals.</p></div><div><span>03</span><b>Prepare</b><p>Identify skill gaps and follow a practical plan.</p></div><div><span>04</span><b>Compete</b><p>Connect with teammates and apply through the organizer.</p></div></div></section>
      <section className="public-cta" id="community"><div><div className="section-kicker">YOUR NEXT CHALLENGE IS OUT THERE</div><h2>Make your next competition a more informed choice.</h2><p>Create your profile and explore opportunities that move you forward.</p><button className="btn btn-coral" onClick={onSignup}>Create your free profile <ArrowRight size={16}/></button></div><img src="/assets/hustly-rocket.png" alt="Hustlyspace rocket"/></section>
    </main>
    <PublicFooter onSignup={onSignup} onLogin={onLogin}/>
  </div>;
}

function FeatureCard({icon,title,text}) { return <article className="public-feature-card"><span className="feature-icon">{icon}</span><h3>{title}</h3><p>{text}</p></article>; }
function PublicFooter({onSignup,onLogin}) { return <footer className="public-footer"><Brand onClick={() => window.scrollTo({top:0,behavior:'smooth'})}/><span>Built to connect, build and grow.</span><div><button onClick={onLogin}>Log in</button><button onClick={onSignup}>Sign up</button></div></footer>; }

function AuthPage({ mode, setMode, onBack, onComplete }) {
  const [email,setEmail] = useState(''); const [password,setPassword] = useState(''); const [name,setName] = useState(''); const [error,setError] = useState(''); const [busy,setBusy] = useState(false); const [confirmation,setConfirmation] = useState(false);
  const submit = async e => {
    e.preventDefault(); setError(''); setConfirmation(false);
    if (!email.includes('@') || password.length < 8) { setError('Enter a valid email and a password with at least 8 characters.'); return; }
    if (mode==='signup' && name.trim().length<2) { setError('Please enter your name.'); return; }
    setBusy(true);
    try {
      const result = await onComplete(mode,email,name,password);
      if (result?.confirmationRequired) setConfirmation(true);
    } catch (err) { setError(err.message || 'Authentication failed.'); }
    finally { setBusy(false); }
  };
  return <main className="auth-shell"><button className="back-home" onClick={onBack}><ArrowLeft size={15}/> Back to Hustlyspace</button><section className="auth-card"><div className="auth-art"><img src="/assets/hustly-rocket.png" alt="Rocket"/><span>YOUR NEXT CHALLENGE STARTS HERE</span></div><div className="auth-form-wrap"><Brand onClick={onBack}/><div className="section-kicker">WELCOME TO HUSTLYSPACE</div><h1>{mode==='signup' ? 'Create your account' : 'Welcome back'}</h1><p>{mode==='signup' ? 'Create a secure account to save your profile and preparation journey.' : 'Log in to continue your Hustlyspace journey.'}</p><form onSubmit={submit} className="auth-form">{mode==='signup' && <label>Full name<input value={name} onChange={e=>setName(e.target.value)} placeholder="Your name" required/></label>}<label>Email address<input type="email" value={email} onChange={e=>setEmail(e.target.value)} placeholder="you@example.com" required autoComplete="email"/></label><label>Password<input type="password" value={password} onChange={e=>setPassword(e.target.value)} placeholder="At least 8 characters" required minLength={8} autoComplete={mode==='signup'?'new-password':'current-password'}/></label>{error && <div className="form-error"><AlertCircle size={14}/>{error}</div>}{confirmation && <div className="form-success"><CheckCircle2 size={14}/> Account created. Check your email for the Supabase confirmation link, then log in.</div>}<button className="btn btn-coral full-btn" type="submit" disabled={busy}>{busy ? 'Please wait…' : mode==='signup' ? 'Create account' : 'Log in'} <ArrowRight size={15}/></button></form><div className="auth-switch">{mode==='signup' ? 'Already have an account?' : "Don't have an account?"} <button onClick={()=>{setError('');setConfirmation(false);setMode(mode==='signup'?'login':'signup')}}>{mode==='signup'?'Log in':'Sign up'}</button></div><div className="demo-note"><ShieldCheck size={13}/> Your account is managed by Supabase Auth. Passwords are never stored in Hustlyspace.</div></div></section></main>;
}
function ProfileWizard({ initial, onComplete, onBack }) {
  const [step,setStep] = useState(1);
  const [saving,setSaving] = useState(false);
  const [saveError,setSaveError] = useState('');
  const [data,setData] = useState({
    name: initial?.name || '', email: initial?.email || '', university: initial?.university || '', major: initial?.major || '', year: initial?.year || 'Year 1', location: initial?.location || '',
    interests: initial?.interests || [], skills: initial?.skills || [], experience: initial?.experience || 'No competition experience',
    goals: initial?.goals || [], hours: initial?.hours || '4–6 hours/week', preferred: initial?.preferred || 'Team-based', challenge: initial?.challenge || 'Best fit'
  });
  const setField = (key,value) => setData(prev=>({...prev,[key]:value}));
  const toggleArray = (key,value) => setData(prev=>({...prev,[key]:prev[key].includes(value)?prev[key].filter(x=>x!==value):[...prev[key],value]}));
  const toggleSkill = skill => setData(prev=>{ const exists=prev.skills.some(s=>s.name===skill); if(exists) return {...prev,skills:prev.skills.filter(s=>s.name!==skill)}; if(prev.skills.length>=5) return prev; return {...prev,skills:[...prev.skills,{name:skill,level:'Beginner',evidence:'Self-assessed'}]}; });
  const updateSkill = (name,field,value) => setData(prev=>({...prev,skills:prev.skills.map(s=>s.name===name?{...s,[field]:value}:s)}));
  const validStep1 = data.name.trim() && data.university.trim() && data.major.trim();
  const next = async () => { if (step===1 && !validStep1) return; if (step<3) { setStep(step+1); return; } setSaving(true); setSaveError(''); try { await onComplete(data); } catch (error) { setSaveError(error.message || 'Could not save your profile. Please try again.'); } finally { setSaving(false); } };
  return <main className="wizard-shell"><button className="back-home" onClick={onBack}><ArrowLeft size={15}/> Back</button><div className="wizard-wrap"><div className="wizard-intro"><div className="section-kicker">SET UP YOUR HUSTLYSPACE PROFILE</div><h1>Let's get to know <em>you.</em></h1><p>Your profile helps us surface competitions that match your current experience and the goals you're working toward.</p><div className="wizard-steps">{[1,2,3].map(n=><div className={step===n?'wizard-step active':step>n?'wizard-step done':'wizard-step'} key={n}><span>{step>n?<Check size={13}/>:`0${n}`}</span><small>{n===1?'About you':n===2?'Skills & experience':'Goals & availability'}</small></div>)}</div></div>
    <section className="wizard-card">
      <div className="wizard-card-head"><span>STEP 0{step} OF 03</span><span>{Math.round(step/3*100)}% complete</span></div><div className="wizard-progress"><i style={{width:`${step/3*100}%`}}/></div>
      {step===1 && <div className="wizard-content"><div className="section-kicker">BASIC INFORMATION</div><h2>Tell us about your background.</h2><p>We'll use this to understand your academic context. You can update it later.</p><div className="form-grid"><label>Full name<input value={data.name} onChange={e=>setField('name',e.target.value)} placeholder="Your full name"/></label><label>University<input value={data.university} onChange={e=>setField('university',e.target.value)} placeholder="Your university"/></label><label>Major / Domain<input value={data.major} onChange={e=>setField('major',e.target.value)} placeholder="e.g. Management Information Systems"/></label><label>Academic year<select value={data.year} onChange={e=>setField('year',e.target.value)}>{['Year 1','Year 2','Year 3','Year 4','Graduate','Other'].map(x=><option key={x}>{x}</option>)}</select></label><label className="full-field">Location<input value={data.location || ''} onChange={e=>setField('location',e.target.value)} placeholder="City / Province"/></label></div></div>}
      {step===2 && <div className="wizard-content"><div className="section-kicker">YOUR COMPETITION EXPERIENCE</div><h2>What can you bring to a team?</h2><p>Select up to 5 key skills. You can set a proficiency level and whether it is self-assessed or supported by experience.</p><div className="skill-picker">{skillCatalog.map(skill=><button type="button" key={skill} className={data.skills.some(s=>s.name===skill)?'skill-chip selected':'skill-chip'} onClick={()=>toggleSkill(skill)}>{data.skills.some(s=>s.name===skill)?<Check size={12}/>:<Plus size={12}/>} {skill}</button>)}</div>{data.skills.length>0 && <div className="selected-skills"><div className="subsection-title">YOUR SELECTED SKILLS ({data.skills.length}/5)</div>{data.skills.map(s=><div className="skill-editor" key={s.name}><b>{s.name}</b><select value={s.level} onChange={e=>updateSkill(s.name,'level',e.target.value)}>{['Beginner','Basic','Intermediate','Advanced'].map(v=><option key={v}>{v}</option>)}</select><select value={s.evidence} onChange={e=>updateSkill(s.name,'evidence',e.target.value)}><option>Self-assessed</option><option>Used in a project</option><option>Competition experience</option><option>Verified credential</option></select></div>)}</div>}<label className="stack-label">Competition experience<select value={data.experience} onChange={e=>setField('experience',e.target.value)}>{['No competition experience','Participated in 1–2 competitions','Participated in 3+ competitions','Reached finalist / won an award'].map(x=><option key={x}>{x}</option>)}</select></label></div>}
      {step===3 && <div className="wizard-content"><div className="section-kicker">YOUR GOALS & PREFERENCES</div><h2>What do you want your next challenge to do for you?</h2><p>Your goals help us balance opportunities that fit today with opportunities that help you grow.</p><div className="subsection-title">AREAS OF INTEREST</div><div className="choice-grid">{['Business & Economics','Technology & Engineering','Science & Research','Design & Creativity','Policy & Society'].map(x=><button key={x} className={data.interests.includes(x)?'choice-card selected':'choice-card'} onClick={()=>toggleArray('interests',x)}><span>{data.interests.includes(x)?<CheckCircle2 size={16}/>:<CircleHelp size={16}/>}</span>{x}</button>)}</div><div className="subsection-title space-top">YOUR GOALS</div><div className="choice-grid">{['Build my portfolio','Gain first competition experience','Challenge myself','Win awards','Explore career interests'].map(x=><button key={x} className={data.goals.includes(x)?'choice-card selected':'choice-card'} onClick={()=>toggleArray('goals',x)}><span>{data.goals.includes(x)?<CheckCircle2 size={16}/>:<CircleHelp size={16}/>}</span>{x}</button>)}</div><div className="form-grid compact-grid"><label>Available preparation time<select value={data.hours} onChange={e=>setField('hours',e.target.value)}>{['1–3 hours/week','4–6 hours/week','6–8 hours/week','9–12 hours/week','12+ hours/week'].map(x=><option key={x}>{x}</option>)}</select></label><label>Preferred format<select value={data.preferred} onChange={e=>setField('preferred',e.target.value)}><option>Team-based</option><option>Individual</option><option>Either</option></select></label><label className="full-field">Challenge preference<select value={data.challenge} onChange={e=>setField('challenge',e.target.value)}><option>Beginner-friendly</option><option>Best fit</option><option>Stretch challenge</option><option>Show me all levels</option></select></label></div></div>}
      {saveError && <div className="form-error"><AlertCircle size={14}/>{saveError}</div>}<div className="wizard-actions"><button className="btn btn-outline-light" onClick={()=>step===1?onBack():setStep(step-1)} disabled={saving}><ArrowLeft size={14}/> {step===1?'Back':'Previous'}</button><button className="btn btn-coral" onClick={next} disabled={saving || (step===1&&!validStep1)}>{saving?'Saving…':step===3?'Complete my profile':'Continue'} <ArrowRight size={14}/></button></div>
    </section></div></main>;
}

function AppHeader({ screen, profile, onNavigate, onLogout, onEditProfile }) {
  const [mobileOpen,setMobileOpen] = useState(false);
  const nav = [ ['home','Home',Home], ['projects','Projects',FolderKanban], ['activities','Your Activities',Activity] ];
  return <header className={mobileOpen?'app-header mobile-open':'app-header'}><div className="app-header-inner"><Brand onClick={()=>onNavigate('home')}/><nav className="app-nav">{nav.map(([id,label,Icon])=><button key={id} className={screen===id?'active':''} onClick={()=>onNavigate(id)}><Icon size={15}/>{label}</button>)}</nav><div className="app-header-actions"><button className="post-link" onClick={()=>setNoticeFallback()}> <Rocket size={13}/> Post a competition</button><button className="create-project" onClick={()=>onNavigate('projects')}>Create Project</button><button className="icon-action" aria-label="Notifications"><Bell size={16}/></button><button className="profile-trigger" onClick={onEditProfile}><span>{(profile?.name || 'A').slice(0,1).toUpperCase()}</span><ChevronDown size={13}/></button><button className="icon-action logout-action" onClick={onLogout} title="Log out"><LogOut size={15}/></button></div><button className="mobile-nav-icon" onClick={()=>setMobileOpen(v=>!v)}><Menu size={19}/></button></div>{mobileOpen&&<nav className="mobile-nav-panel">{nav.map(([id,label,Icon])=><button key={id} onClick={()=>{onNavigate(id);setMobileOpen(false)}}><Icon size={15}/>{label}</button>)}</nav>}</header>;
}
function setNoticeFallback() { window.alert('Organizer publishing remains part of the existing Hustlyspace workflow.'); }

function HomePage({ profile, savedIds, onOpen, onSave, onProfile }) {
  const [query,setQuery] = useState(''); const [statuses,setStatuses] = useState(['Open']); const [types,setTypes] = useState([]); const [categories,setCategories] = useState([]); const [experience,setExperience] = useState('All'); const [sort,setSort] = useState('deadline');
  const toggle = (values,setter,value) => setter(prev=>prev.includes(value)?prev.filter(x=>x!==value):[...prev,value]);
  const matches = useMemo(()=>{
    const q=query.toLowerCase().trim();
    const results=competitions.filter(c=>{
      const text=`${c.title} ${c.organizer} ${c.category} ${c.type} ${c.skills.join(' ')}`.toLowerCase();
      const statusOk=statuses.length===0||statuses.includes(c.status);
      const typeOk=types.length===0||types.includes(c.type);
      const categoryOk=categories.length===0||categories.includes(c.category);
      const expOk=experience==='All'||c.experience.toLowerCase().includes(experience.toLowerCase())||c.experience==='Beginner–Advanced';
      return (!q||text.includes(q))&&statusOk&&typeOk&&categoryOk&&expOk;
    });
    return results.sort((a,b)=>sort==='deadline'?a.daysLeft-b.daysLeft:sort==='title'?a.title.localeCompare(b.title):b.daysLeft-a.daysLeft);
  },[query,statuses,types,categories,experience,sort]);
  const clear=()=>{setQuery('');setStatuses([]);setTypes([]);setCategories([]);setExperience('All');};
  return <main className="page-shell home-page">
    <section className="home-welcome"><div><div className="section-kicker">YOUR HUSTLYSPACE</div><h1>Discover your next opportunity, {profile?.name?.split(' ')[0] || 'there'}.</h1><p>Explore competitions, meet collaborators and take your next step.</p></div><div className="welcome-profile"><span className="avatar-large">{(profile?.name || 'A').slice(0,1).toUpperCase()}</span><div><b>{profile?.name || 'Student'}</b><small>{profile?.major || 'Complete your profile'}</small><button onClick={onProfile}>Edit profile <ArrowRight size={12}/></button></div></div></section>
    <form className="home-search" onSubmit={e=>e.preventDefault()}><Search size={17}/><input value={query} onChange={e=>setQuery(e.target.value)} placeholder="Search competitions by title, skill or keyword"/><button type="submit">Search</button></form>
    <PersonalizedRecommendations />
    <section className="home-grid">
      <aside className="filter-panel"><div className="panel-heading">Filters <SlidersHorizontal size={15}/></div>
        <FilterGroup title="STATUS" values={['Upcoming','Open','Ongoing','Completed']} selected={statuses} onToggle={v=>toggle(statuses,setStatuses,v)}/>
        <FilterGroup title="COMPETITION TYPE" values={['Hackathon','Case Competition','Pitch / Startup','Research / Paper']} selected={types} onToggle={v=>toggle(types,setTypes,v)}/>
        <FilterGroup title="CATEGORY" values={['Business & Economics','Technology & Engineering','Science & Research','Policy & Society']} selected={categories} onToggle={v=>toggle(categories,setCategories,v)}/>
        <div className="filter-section"><div className="filter-label">EXPERIENCE LEVEL</div>{['All','Beginner','Intermediate','Advanced'].map(v=><label className="radio-row" key={v}><input type="radio" name="experience" checked={experience===v} onChange={()=>setExperience(v)}/>{v==='All'?'Any experience':v}</label>)}</div>
        <button className="clear-filters" onClick={clear}>Clear all filters</button>
      </aside>
      <section className="competition-list-column">
        <div className="compass-inline-banner"><div className="banner-rocket"><Rocket size={22}/></div><div><b>Find a challenge that fits your next step.</b><span>Use your profile to explore opportunities that match your skills, experience and goals.</span></div><Pill tone="teal">Personalized discovery</Pill></div>
        <div className="list-heading"><div><b>{matches.length} opportunities</b><span>Competition opportunities on Hustlyspace</span></div><select value={sort} onChange={e=>setSort(e.target.value)}><option value="deadline">Deadline soon</option><option value="newest">Farthest deadline</option><option value="title">A–Z</option></select></div>
        {matches.map(c=><CompetitionCard key={c.id} competition={c} profile={profile} saved={savedIds.includes(c.id)} onOpen={()=>onOpen(c.id)} onSave={()=>onSave(c.id)}/>)}
        {!matches.length&&<div className="empty-state"><Search size={25}/><b>No competitions found</b><span>Try changing your keywords or filters.</span><button className="btn btn-outline-light" onClick={clear}>Clear filters</button></div>}
        <div className="data-footnote"><Info size={13}/> Competition records shown here are illustrative prototype data, not Hustlyspace's live inventory.</div>
      </section>
      <aside className="right-rail">
        <div className="rail-card"><h3><TrendingUp size={15}/> Trending now</h3>{competitions.slice(0,3).map(c=><button className="trending-item" key={c.id} onClick={()=>onOpen(c.id)}><span className="mini-symbol"><Rocket size={13}/></span><span><b>{c.title}</b><small>{c.category}</small></span></button>)}</div>
        <div className="rail-card"><h3><CalendarDays size={15}/> Upcoming deadlines</h3>{competitions.slice().sort((a,b)=>a.daysLeft-b.daysLeft).slice(0,3).map(c=><button className="deadline-item" key={c.id} onClick={()=>onOpen(c.id)}><span>{c.title}</span><b>{c.daysLeft}d</b></button>)}</div>
        <div className="rail-card profile-strength"><h3><GraduationCap size={15}/> Profile strength</h3><div className="strength-value">{getProfileCompleteness(profile)}%</div><div className="strength-track"><i style={{width:`${getProfileCompleteness(profile)}%`}}/></div><small>{getProfileCompleteness(profile)>=80?'Your profile has enough detail for more relevant recommendations.':'Add your academic background, skills and evidence to improve recommendations.'}</small><button onClick={onProfile}>Review profile <ArrowRight size={12}/></button></div>
        <div className="rail-card rocket-tip"><img src="/assets/hustly-rocket.png" alt="Rocket"/><b>Prepare with purpose</b><p>Understand judging criteria and focus on the skills that matter for your chosen competition.</p></div>
      </aside>
    </section>
  </main>;
}

function FilterGroup({title,values,selected,onToggle}) { return <div className="filter-section"><div className="filter-label">{title}</div>{values.map(v=><label className="check-row" key={v}><input type="checkbox" checked={selected.includes(v)} onChange={()=>onToggle(v)}/><span>{v}</span></label>)}</div>; }

function CompetitionCard({ competition, profile, saved, onOpen, onSave }) {
  const match=scoreCompetition(profile,competition);
  return <article className="competition-card clickable-card" role="link" tabIndex={0} aria-label={`Open ${competition.title} details`} onClick={onOpen} onKeyDown={e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();onOpen();}}}>
    <div className={`competition-art ${competition.id==='comp-01'?'art-coral':competition.id==='comp-02'?'art-teal':competition.id==='comp-03'?'art-green':'art-blue'}`}><Rocket size={25}/><small>{competition.type}</small></div>
    <div className="competition-card-body"><div className="card-title-line"><h3 className="card-title">{competition.title}</h3><Pill tone="open">{competition.status}</Pill></div><div className="card-organizer">{competition.organizer}</div><div className="meta-line"><span><Clock3 size={12}/>{competition.daysLeft} days left</span><span><MapPin size={12}/>{competition.location}</span><span><CalendarDays size={12}/>{competition.deadline}</span></div><div className="tag-line"><Pill>{competition.type}</Pill><Pill>{competition.category}</Pill><Pill>Team {competition.team}</Pill><Pill>{competition.experience}</Pill></div><div className="card-match"><span className="match-dot"/> <b>{match.score}% profile alignment</b><span>Demo estimate · not winning probability</span></div></div>
    <div className="card-actions"><button className={saved?'save-btn saved':'save-btn'} onClick={e=>{e.stopPropagation();onSave();}} title={saved?'Remove saved':'Save competition'} aria-label={saved?'Remove saved competition':'Save competition'}>{saved?<BookmarkCheck size={16}/>:<Bookmark size={16}/>}</button><span className="card-open-hint">Open details <ChevronRight size={14}/></span></div>
  </article>;
}

function CompetitionDetail({ competition, profile, match, saved, onToggleSave, onPrepare, onRegister, onTeam, onBack }) {
  const [tab,setTab] = useState('overview');
  const historyAvailable = competition.seasonDataStatus==='illustrative' && competition.seasons.length>0;
  const [notice,setNotice] = useState('');
  return <main className="page-shell detail-page">
    <button className="back-link" onClick={onBack}><ArrowLeft size={14}/> Back to competitions</button>
    <div className="detail-layout"><section className="detail-main">
      <div className="competition-cover"><div className="cover-stars">✦　·　✧　　·　✦</div><div><Pill tone="open">{competition.status}</Pill><Pill>{competition.type}</Pill><h1>{competition.title}</h1><p>Hosted by {competition.organizer}</p></div><Rocket className="cover-rocket" size={72}/></div>
      <div className="detail-tabbar">{[['overview','Overview'],['intelligence','Historical insights'],['rubric','Evaluation rubric']].map(([id,label])=><button key={id} className={tab===id?'active':''} onClick={()=>setTab(id)}>{label}</button>)}</div>
      {tab==='overview'&&<div className="detail-section"><h2>About this competition</h2><p>{competition.description}</p><div className="fact-grid"><Fact label="Application deadline" value={competition.deadline}/><Fact label="Team format" value={competition.team}/><Fact label="Experience level" value={competition.experience}/><Fact label="Location" value={competition.location}/></div><h3>Eligibility & participation</h3><div className="eligibility-box"><div><ShieldCheck size={16}/><span><b>Eligible participants</b><small>{competition.eligibility} · Confirm final requirements in the official booklet.</small></span></div><div><Users size={16}/><span><b>Team format</b><small>{competition.team}</small></span></div></div><div className="fit-card"><div className="fit-card-header"><div><div className="section-kicker">YOUR COMPETITION FIT</div><h3>How well does this opportunity align with you?</h3></div><div className="fit-score">{match.score}<small>/100</small></div></div><div className="fit-bars">{[['Skills',match.skill],['Interests',match.interest],['Experience',match.experience],['Readiness',match.readiness]].map(([label,value])=><div className="fit-bar" key={label}><span>{label}</span><div><i style={{width:`${value}%`}}/></div><b>{value}%</b></div>)}</div><div className="fit-reasons">{match.reasons.length?match.reasons.map(r=><span key={r}><CheckCircle2 size={13}/>{r}</span>):<span><Info size={13}/>Complete more of your profile for a more relevant fit assessment.</span>}</div><small className="disclaimer">Illustrative profile-alignment score. It is not a probability of admission or winning.</small></div><h3>Skills highlighted by this competition</h3><div className="tag-line large-tags">{competition.skills.map(s=><Pill tone="teal" key={s}>{s}</Pill>)}</div></div>}
      {tab==='intelligence'&&<div className="detail-section"><div className="section-heading-row"><div><div className="section-kicker">COMPETITION INTELLIGENCE</div><h2>Historical season overview</h2><p>Compare participation and progression where season data is available.</p></div><Pill tone="teal">Data-aware</Pill></div>{historyAvailable?<><div className="history-demo-alert"><AlertCircle size={15}/><span><b>Illustrative demo data</b><small>These sample figures are not official statistics. Replace them with organizer-provided or public verified sources before presenting.</small></span></div><div className="stat-grid">{[{label:'Registered teams',value:competition.seasons.at(-1).registered},{label:'Valid submissions',value:competition.seasons.at(-1).valid},{label:'Advanced to round 2',value:competition.seasons.at(-1).round2},{label:'Finalists',value:competition.seasons.at(-1).finalists}].map(x=><div className="stat-card" key={x.label}><b>{x.value}</b><span>{x.label}</span></div>)}</div><div className="table-wrap"><table><thead><tr><th>Season</th><th>Registered</th><th>Valid</th><th>Round 2</th><th>Finalists</th></tr></thead><tbody>{competition.seasons.map(s=><tr key={s.year}><td>{s.year}</td><td>{s.registered}</td><td>{s.valid}</td><td>{s.round2}</td><td>{s.finalists}</td></tr>)}</tbody></table></div><div className="source-line"><ShieldCheck size={13}/> Source status: illustrative mock dataset; no verified source attached.</div></>:<div className="not-disclosed"><Info size={22}/><b>Historical figures not disclosed</b><span>No verified season participation data is included in this prototype record. Hustlyspace should not estimate missing numbers.</span></div>}<h3>What the historical figures can and cannot tell you</h3><p>Historical progression rates describe prior cohorts and competition stages. They do not predict an individual student's chance of selection or winning.</p></div>}
      {tab==='rubric'&&<div className="detail-section"><div className="section-kicker">EVALUATION FRAMEWORK</div><h2>What will be evaluated?</h2><p>Criteria below are demo placeholders until checked against the organizer's official rubric.</p><div className="rubric-rows">{competition.rubric.map(([name,weight])=><div className="rubric-row" key={name}><div><b>{name}</b><span>{weight}%</span></div><div className="rubric-bar"><i style={{width:`${weight*3}%`}}/></div></div>)}</div><div className="tag-line large-tags">{competition.skills.map(s=><Pill tone="teal" key={s}>{s}</Pill>)}</div><div className="source-line"><Info size={13}/> Validate the criteria against the official competition document.</div></div>}
    </section><aside className="detail-side"><div className="action-card"><div className="section-kicker">YOUR NEXT STEP</div><h3>Interested in this opportunity?</h3><p>Review the opportunity, understand your fit and generate a preparation plan based on the competition requirements.</p><button className="btn btn-coral full-btn" onClick={onPrepare}><Sparkles size={15}/> Save & analyze my readiness</button><button className="btn btn-outline-light full-btn" onClick={()=>onToggleSave(competition.id)}>{saved?<BookmarkCheck size={15}/>:<Bookmark size={15}/>} {saved?'Saved to your activities':'Save for later'}</button><div className="side-separator"/><button className="btn btn-outline-light full-btn" onClick={onTeam}><Users size={15}/> Find teammates</button><button className="btn btn-outline-light full-btn" onClick={onRegister}><ExternalLink size={15}/> Register on official website</button><small>Registration is completed on the organizer's official website, not inside Hustlyspace.</small></div><div className="mini-info-card"><h4><CalendarCheck size={15}/> Key dates</h4><b>{competition.deadline}</b><span>Application deadline</span><b>{competition.team}</b><span>Team format</span></div></aside></div>
    <div className="detail-bottom-nav"><button className="btn btn-outline-light" onClick={onBack}><ArrowLeft size={14}/> Back to discovery</button><button className="btn btn-coral" onClick={onPrepare}>Save & analyze my readiness <ArrowRight size={14}/></button></div>
  </main>;
}
function Fact({label,value}) { return <div className="fact"><span>{label}</span><b>{value}</b></div>; }

function ReadinessPage({ competition, profile, onUpdateProfile, onRegister, onTeam, onBack }) {
  const match = scoreCompetition(profile, competition);
  const [plan, setPlan] = useState(null);
  const [loading, setLoading] = useState(true);
  const [savingTaskId, setSavingTaskId] = useState('');
  const [error, setError] = useState('');

  const loadOrGenerate = async (force = false) => {
    setLoading(true); setError('');
    try {
      if (!force) {
        const existing = await preparationApi.listPlans(competition.id);
        if (existing.length) { setPlan(existing[0]); setLoading(false); return; }
      }
      const generated = await preparationApi.generatePlan({
        competition_slug: competition.id,
        competition_title: competition.title,
        competition_description: competition.description,
        required_skills: competition.skills,
        rubric_criteria: competition.rubric.map(([criterion, weight_percent]) => ({ criterion, weight_percent })),
        deadline_label: competition.deadline,
      });
      setPlan(generated);
    } catch (err) {
      setError(err.message || 'Could not generate your AI preparation plan.');
    } finally { setLoading(false); }
  };

  useEffect(() => { loadOrGenerate(false); }, [competition.id]);

  const completedIds = plan?.completed_task_ids || [];
  const roadmap = plan?.plan_data?.roadmap || [];
  const percent = roadmap.length ? Math.round(completedIds.length / roadmap.length * 100) : 0;
  const toggleTask = async (task, checked) => {
    if (!plan || savingTaskId) return;
    setSavingTaskId(task.task_id); setError('');
    try {
      const updated = await preparationApi.updateTask(plan.plan_id, task.task_id, checked);
      setPlan(updated);
    } catch (err) { setError(err.message || 'Could not save checklist progress.'); }
    finally { setSavingTaskId(''); }
  };

  return <main className="page-shell readiness-page"><button className="back-link" onClick={onBack}><ArrowLeft size={14}/> Back to competition</button><div className="readiness-heading"><div><div className="section-kicker">YOUR PERSONALIZED PREPARATION</div><h1>Let's get you competition-ready.</h1><p>Hustlyspace analyzes your saved profile against the competition information and creates an actionable preparation roadmap.</p></div><div className="readiness-rocket"><img src="/assets/hustly-rocket.png" alt="Rocket"/></div></div><div className="selected-comp-banner"><div><Pill tone="teal">Selected competition</Pill><h2>{competition.title}</h2><p>{competition.organizer} · Deadline label: {competition.deadline}</p></div><div className="selected-fit"><b>{match.score}%</b><span>Prototype profile alignment</span></div></div>
    {error && <div className="api-state api-error"><AlertCircle size={18}/><div><b>{loading ? 'Preparing your plan' : 'Preparation plan issue'}</b><span>{error}</span><small>Check that Supabase login is active, your profile is complete, PostgreSQL migration 0007 has run, and OPENAI_API_KEY is configured on the backend.</small><button className="text-action" onClick={()=>loadOrGenerate(false)}>Try again <ArrowRight size={13}/></button></div></div>}
    {loading ? <section className="panel plan-panel plan-loading"><Sparkles size={22}/><h2>Creating your personalized roadmap…</h2><p>Hustlyspace is comparing your profile, skills and experience with this competition.</p></section> : plan ? <>
      <div className="plan-saved-banner"><ShieldCheck size={14}/><span>This AI-generated plan and checklist are saved to your account in PostgreSQL. Checked tasks sync across sessions.</span></div>
      <div className="readiness-grid"><section className="panel readiness-panel"><div className="section-heading-row"><div><div className="section-kicker">AI SKILL GAP ANALYSIS</div><h2>Where you stand today</h2><p>Based on your persisted student profile and the requirements supplied for this competition.</p></div><Pill tone="coral">AI analysis</Pill></div><div className="plan-summary"><h3>{plan.plan_data.plan_title}</h3><p>{plan.plan_data.summary}</p></div><div className="skill-gap-list">{(plan.plan_data.skill_gaps || []).map((skill,index)=><div className="gap-row" key={`${skill.skill_name}-${index}`}><div><b>{skill.skill_name}</b><span>Current: {skill.current_level} · Target: {skill.target_level}</span><small>{skill.rationale}</small></div><Pill tone={skill.priority==='high'?'coral':skill.priority==='medium'?'teal':'open'}>{skill.priority} priority</Pill></div>)}</div><div className="assessment-note"><Info size={14}/> Self-assessed skills and experience records are contextual inputs, not a verified assessment or guarantee of competition success.</div><button className="text-action" onClick={onUpdateProfile}>Update my skills <ArrowRight size={13}/></button></section>
      <section className="panel plan-panel"><div className="plan-top"><div><div className="section-kicker">AI PREPARATION ROADMAP</div><h2>Your {plan.plan_data.timeframe_days}-day plan</h2><p>{plan.plan_data.roadmap.length} actionable tasks tailored to your profile and available preparation time.</p></div><div className="progress-ring" style={{'--progress':`${percent*3.6}deg`}}><div><b>{percent}%</b><small>Done</small></div></div></div><div className="task-progress-line"><i style={{width:`${percent}%`}}/></div><div className="task-list">{roadmap.map(task=><label className={completedIds.includes(task.task_id)?'prep-task completed':'prep-task'} key={task.task_id}><input type="checkbox" checked={completedIds.includes(task.task_id)} disabled={Boolean(savingTaskId)} onChange={e=>toggleTask(task,e.target.checked)}/><span className="task-check"><Check size={12}/></span><span className="task-copy"><small>{task.day_range} · {task.phase} · {task.skill_focus} · {task.estimated_hours}h</small><b>{task.title}</b><span>{task.description}</span><em>Deliverable: {task.deliverable}</em></span></label>)}</div><div className="plan-footnote"><ShieldCheck size={14}/> Plan content is AI-generated from supplied profile and competition fields. Confirm official rules, current deadlines and deliverables with the organizer.</div><button className="text-action" onClick={()=>loadOrGenerate(true)} disabled={loading}>Generate a new plan <Sparkles size={13}/></button></section></div>
      {(plan.plan_data.weekly_advice?.length > 0 || plan.plan_data.assumptions_and_limits?.length > 0) && <section className="panel plan-notes"><h3>Planning notes</h3>{plan.plan_data.weekly_advice?.length > 0 && <><b>Weekly advice</b><ul>{plan.plan_data.weekly_advice.map((item,i)=><li key={i}>{item}</li>)}</ul></>}{plan.plan_data.assumptions_and_limits?.length > 0 && <><b>Assumptions and limitations</b><ul>{plan.plan_data.assumptions_and_limits.map((item,i)=><li key={i}>{item}</li>)}</ul></>}</section>}
      </> : null}
    <div className="readiness-actions"><button className="btn btn-outline-light" onClick={onTeam}><Users size={14}/> Find teammates</button><button className="btn btn-coral" onClick={onRegister}>Continue to official registration <ExternalLink size={14}/></button></div></main>;
}
function ProjectsPage() {
  const [filter,setFilter] = useState('All');
  const projects=[{name:'AI-powered Student Planner',type:'Technology',status:'Recruiting',roles:'Frontend, AI/ML',desc:'Building a student planning tool with intelligent task prioritization.'},{name:'Sustainable Campus Initiative',type:'Business',status:'Recruiting',roles:'Research, Marketing',desc:'A student-led initiative exploring practical sustainability on campus.'},{name:'Retail Analytics Dashboard',type:'Data',status:'In progress',roles:'Data Analyst',desc:'Turning retail transaction data into business insights.'}];
  const list=projects.filter(p=>filter==='All'||p.status===filter);
  return <main className="page-shell existing-page"><div className="page-heading"><div><div className="section-kicker">EXISTING HUSTLYSPACE WORKFLOW</div><h1>Projects</h1><p>Discover projects, explore open roles and connect with teams building something together.</p></div><button className="btn btn-coral"><Plus size={14}/> Create project</button></div><div className="project-filters">{['All','Recruiting','In progress'].map(x=><button className={filter===x?'chip active':'chip'} key={x} onClick={()=>setFilter(x)}>{x}</button>)}</div><div className="project-grid">{list.map(p=><article className="project-card" key={p.name}><div className="project-card-top"><Pill tone="teal">{p.type}</Pill><Pill tone={p.status==='Recruiting'?'open':'default'}>{p.status}</Pill></div><h3>{p.name}</h3><p>{p.desc}</p><div className="project-roles"><Users size={13}/>{p.roles}</div><button className="view-link">View project <ArrowRight size={13}/></button></article>)}</div><div className="data-footnote"><Info size={13}/> Projects are illustrative examples to represent the existing Hustlyspace workflow.</div></main>;
}

function ActivitiesPage({ savedIds, preparingIds, tasksDone, onOpen, onResume }) {
  const saved=competitions.filter(c=>savedIds.includes(c.id));
  const preparing=competitions.filter(c=>preparingIds.includes(c.id));
  const totalTasks=6;
  return <main className="page-shell existing-page"><div className="page-heading"><div><div className="section-kicker">YOUR STUDENT JOURNEY</div><h1>Your Activities</h1><p>Your saved opportunities and preparation plans stay here, so you can return without losing progress.</p></div></div>
    <div className="activity-summary"><div><b>{saved.length}</b><span>Saved competitions</span></div><div><b>{preparing.length}</b><span>Preparation plans</span></div><div><b>{preparing.reduce((sum,c)=>sum+(tasksDone[c.id]||[]).length,0)}</b><span>Tasks completed</span></div></div>
    <section className="activity-section"><div className="section-heading-row"><div><h2>Competitions you're interested in</h2><p>Saved opportunities appear here.</p></div></div>{saved.length?saved.map(c=><article className="activity-row" key={c.id}><div className="activity-symbol"><Rocket size={19}/></div><div className="activity-copy"><b>{c.title}</b><span>{c.organizer} · Deadline {c.deadline}</span><Pill tone="teal">Saved / Interested</Pill></div><button className="btn btn-outline-light" onClick={()=>onOpen(c.id)}>View details</button></article>):<div className="empty-state compact-empty"><Bookmark size={22}/><b>No saved competitions yet</b><span>Explore opportunities and save the ones you are interested in.</span></div>}</section>
    <section className="activity-section"><div className="section-heading-row"><div><h2>My preparation plans</h2><p>Progress is saved automatically on this browser in the prototype.</p></div></div>{preparing.length?preparing.map(c=>{const done=(tasksDone[c.id]||[]).length;const percent=Math.round(done/totalTasks*100);return <article className="activity-row plan-activity-row" key={c.id}><div className="activity-symbol coral-symbol"><BookOpenCheck size={19}/></div><div className="activity-copy"><b>{c.title}</b><span>{done}/{totalTasks} tasks completed · {percent}% complete</span><div className="activity-progress"><i style={{width:`${percent}%`}}/></div><Pill tone="open">Preparing</Pill></div><button className="btn btn-coral" onClick={()=>onResume(c.id)}>Continue plan <ArrowRight size={14}/></button></article>}):<div className="empty-state compact-empty"><BookOpenCheck size={22}/><b>No preparation plan yet</b><span>Open a competition and choose “Save & analyze my readiness” to start a plan.</span></div>}</section>
    <div className="activity-storage-note"><ShieldCheck size={15}/><span><b>Where is this saved?</b> In this prototype, your checklist is stored in this browser's local storage and remains after refresh on the same browser/device. It is not yet synced to an account or across devices. In production, it should be stored in your Hustlyspace account and synced across devices.</span></div>
  </main>;
}

function ProfilePage({ profile, onSave }) {
  const normalizedSkills=(profile?.skills||[]).map(s=>typeof s==='string'?{name:s,level:'Beginner',evidence:'Self-assessed',evidenceUrl:''}:{evidenceUrl:'',...s});
  const [draft,setDraft] = useState({
    ...initialProfile,
    ...(profile||{}),
    skills: normalizedSkills,
    tagline: profile?.tagline || '', bio: profile?.bio || '', tribe: profile?.tribe || '',
    avatarUrl: profile?.avatarUrl || '', coverUrl: profile?.coverUrl || '',
    birthday: profile?.birthday || '', gender: profile?.gender || '', province: profile?.province || profile?.location || '',
    instagram: profile?.instagram || '', facebook: profile?.facebook || '', linkedin: profile?.linkedin || '', portfolio: profile?.portfolio || '', cvUrl: profile?.cvUrl || '',
    domain: profile?.domain || profile?.major || '', publicProfile: profile?.publicProfile ?? true,
    projects: profile?.projects || [], competitionRecords: profile?.competitionRecords || []
  });
  const [skill,setSkill] = useState('');
  const [projectDraft,setProjectDraft] = useState({title:'',role:'',year:'2026',link:''});
  const [competitionDraft,setCompetitionDraft] = useState({title:'',organizer:'',result:'',year:'2026'});
  const change=(key,value)=>setDraft(p=>({...p,[key]:value}));
  const addSkill=()=>{
    const chosen=skill.trim();
    if(chosen&&!draft.skills.some(s=>s.name.toLowerCase()===chosen.toLowerCase())&&draft.skills.length<5){
      change('skills',[...draft.skills,{name:chosen,level:'Beginner',evidence:'Self-assessed',evidenceUrl:''}]);setSkill('');
    }
  };
  const updateSkill=(index,field,value)=>change('skills',draft.skills.map((item,i)=>i===index?{...item,[field]:value}:item));
  const addProject=()=>{if(projectDraft.title.trim()){change('projects',[...draft.projects,{...projectDraft,title:projectDraft.title.trim()}]);setProjectDraft({title:'',role:'',year:'2026',link:''});}};
  const addCompetition=()=>{if(competitionDraft.title.trim()){change('competitionRecords',[...draft.competitionRecords,{...competitionDraft,title:competitionDraft.title.trim()}]);setCompetitionDraft({title:'',organizer:'',result:'',year:'2026'});}};
  const required=[draft.name,draft.university,draft.major,draft.bio,draft.domain,draft.skills.length,draft.cvUrl];
  const strength=Math.round(required.filter(v=>Array.isArray(v)?v.length>0:Boolean(String(v||'').trim())).length/required.length*100);
  const socialFields=[['Instagram','instagram'],['Facebook','facebook'],['LinkedIn','linkedin'],['Portfolio / GitHub','portfolio']];
  const tribes=[['🔥','Ferno'],['💧','Ocea'],['☘️','Jade'],['⭐','Aura']];
  return <main className="page-shell profile-page"><div className="page-heading"><div><div className="section-kicker">YOUR HUSTLYSPACE PROFILE</div><h1>Edit your profile</h1><p>Build a useful student portfolio. You can update these details at any time.</p></div><Pill tone="teal">{strength}% profile completeness</Pill></div>
    <div className="profile-strength-wide"><div><span>Profile completeness</span><b>{strength}%</b></div><i><span style={{width:`${strength}%`}}/></i><small>Complete your academic details, skills and portfolio evidence to improve personalized matching.</small></div>
    <div className="profile-edit-layout"><section className="panel profile-edit-card">
      <h2>1. Public profile</h2><p>These are the first details teammates and recruiters can use to understand you.</p>
      <div className="form-grid"><label>Full name<input value={draft.name||''} onChange={e=>change('name',e.target.value)} placeholder="Your full name"/></label><label>Tagline / headline<input value={draft.tagline} onChange={e=>change('tagline',e.target.value)} maxLength={100} placeholder="e.g. MIS student interested in product and innovation"/></label><label className="full-field">About you<textarea value={draft.bio} onChange={e=>change('bio',e.target.value)} maxLength={750} rows={4} placeholder="What should teammates or organizers know about you? Mention your interests, strengths and what you hope to contribute."/><small className="field-hint">{draft.bio.length}/750 characters</small></label><label>Avatar image URL<input value={draft.avatarUrl} onChange={e=>change('avatarUrl',e.target.value)} placeholder="https://..."/></label><label>Cover image URL<input value={draft.coverUrl} onChange={e=>change('coverUrl',e.target.value)} placeholder="https://..."/></label></div>
      <h2>2. Your tribe</h2><p>Select the community identity that you want displayed on your profile.</p><div className="tribe-picker">{tribes.map(([emoji,name])=><button type="button" key={name} className={draft.tribe===name?'tribe-option selected':'tribe-option'} onClick={()=>change('tribe',draft.tribe===name?'':name)}><span>{emoji}</span>{name}</button>)}</div>
      <h2>3. Academic & personal information</h2><p>Optional details help complete your student profile. Sensitive personal fields are not used in competition-fit scoring.</p>
      <div className="form-grid"><label>University<input value={draft.university||''} onChange={e=>change('university',e.target.value)} placeholder="University name"/></label><label>Major<input value={draft.major||''} onChange={e=>change('major',e.target.value)} placeholder="Your major"/></label><label>Academic year<select value={draft.year||'Year 1'} onChange={e=>change('year',e.target.value)}>{['Year 1','Year 2','Year 3','Year 4','Graduate','Other'].map(x=><option key={x}>{x}</option>)}</select></label><label>Domain<input value={draft.domain||''} onChange={e=>change('domain',e.target.value)} placeholder="e.g. Business, Technology, Research"/></label><label>City / Province<input value={draft.province||''} onChange={e=>change('province',e.target.value)} placeholder="City / Province"/></label><label>Birthday<input type="date" value={draft.birthday||''} onChange={e=>change('birthday',e.target.value)}/></label><label>Gender <select value={draft.gender||''} onChange={e=>change('gender',e.target.value)}><option value="">Prefer not to say</option><option>Female</option><option>Male</option><option>Non-binary</option><option>Self-describe</option></select></label><label>CV / Resume URL<input value={draft.cvUrl||''} onChange={e=>change('cvUrl',e.target.value)} placeholder="Paste a Google Drive / portfolio link"/></label></div>
      <h2>4. Social & portfolio links</h2><div className="form-grid">{socialFields.map(([label,key])=><label key={key}>{label}<input value={draft[key]||''} onChange={e=>change(key,e.target.value)} placeholder={`Your ${label} URL`}/></label>)}</div>
      <h2>5. Expertise & skill evidence</h2><p>Choose up to five key skills, then indicate your proficiency and where you have demonstrated them.</p><div className="add-skill-row"><select value={skill} onChange={e=>setSkill(e.target.value)}><option value="">Select a skill to add</option>{skillCatalog.filter(x=>!draft.skills.some(s=>s.name===x)).map(x=><option key={x}>{x}</option>)}</select><button className="btn btn-outline-light" onClick={addSkill} disabled={!skill||draft.skills.length>=5}><Plus size={13}/> Add skill</button></div><div className="skill-cap-note">{draft.skills.length}/5 skills selected</div>{draft.skills.map((item,index)=><div className="skill-evidence-row" key={`${item.name}-${index}`}><div className="skill-row-heading"><b>{item.name}</b><button type="button" onClick={()=>change('skills',draft.skills.filter((_,i)=>i!==index))}>Remove</button></div><div className="form-grid"><label>Proficiency<select value={item.level||'Beginner'} onChange={e=>updateSkill(index,'level',e.target.value)}>{['Beginner','Basic','Intermediate','Advanced'].map(x=><option key={x}>{x}</option>)}</select></label><label>Evidence type<select value={item.evidence||'Self-assessed'} onChange={e=>updateSkill(index,'evidence',e.target.value)}>{['Self-assessed','Used in a project','Competition experience','Verified credential','Peer endorsed'].map(x=><option key={x}>{x}</option>)}</select></label><label className="full-field">Proof link (optional)<input value={item.evidenceUrl||''} onChange={e=>updateSkill(index,'evidenceUrl',e.target.value)} placeholder="Link to project, certificate or competition deliverable"/></label></div></div>)}
      <h2>6. Competition profile & preferences</h2><div className="form-grid"><label>Competition experience<select value={draft.experience||'No competition experience'} onChange={e=>change('experience',e.target.value)}>{['No competition experience','Participated in 1–2 competitions','Participated in 3+ competitions','Reached finalist / won an award'].map(x=><option key={x}>{x}</option>)}</select></label><label>Available preparation time<select value={draft.hours||'4–6 hours/week'} onChange={e=>change('hours',e.target.value)}>{['1–3 hours/week','4–6 hours/week','6–8 hours/week','9–12 hours/week','12+ hours/week'].map(x=><option key={x}>{x}</option>)}</select></label><label>Preferred format<select value={draft.preferred||'Either'} onChange={e=>change('preferred',e.target.value)}><option>Team-based</option><option>Individual</option><option>Either</option></select></label><label>Challenge preference<select value={draft.challenge||'Best fit'} onChange={e=>change('challenge',e.target.value)}><option>Beginner-friendly</option><option>Best fit</option><option>Stretch challenge</option><option>Show me all levels</option></select></label></div><div className="choice-grid">{['Business & Economics','Technology & Engineering','Science & Research','Design & Creativity','Policy & Society'].map(x=><button type="button" key={x} className={draft.interests.includes(x)?'choice-card selected':'choice-card'} onClick={()=>change('interests',draft.interests.includes(x)?draft.interests.filter(y=>y!==x):[...draft.interests,x])}><span>{draft.interests.includes(x)?<CheckCircle2 size={15}/>:<CircleHelp size={15}/>}</span>{x}</button>)}</div><div className="choice-grid goals-grid">{['Build my portfolio','Gain first competition experience','Challenge myself','Win awards','Explore career interests'].map(x=><button type="button" key={x} className={draft.goals.includes(x)?'choice-card selected':'choice-card'} onClick={()=>change('goals',draft.goals.includes(x)?draft.goals.filter(y=>y!==x):[...draft.goals,x])}><span>{draft.goals.includes(x)?<CheckCircle2 size={15}/>:<CircleHelp size={15}/>}</span>{x}</button>)}</div>
      <h2>7. Projects</h2><p>Add selected projects to showcase what you have built or contributed to.</p><div className="record-entry-grid"><input value={projectDraft.title} onChange={e=>setProjectDraft(p=>({...p,title:e.target.value}))} placeholder="Project name"/><input value={projectDraft.role} onChange={e=>setProjectDraft(p=>({...p,role:e.target.value}))} placeholder="Your role"/><input value={projectDraft.year} onChange={e=>setProjectDraft(p=>({...p,year:e.target.value}))} placeholder="Year"/><input value={projectDraft.link} onChange={e=>setProjectDraft(p=>({...p,link:e.target.value}))} placeholder="Project URL"/><button className="btn btn-outline-light" onClick={addProject}><Plus size={13}/> Add project</button></div>{draft.projects.map((item,index)=><div className="record-item" key={`${item.title}-${index}`}><span><b>{item.title}</b><small>{item.role} · {item.year}</small></span><button onClick={()=>change('projects',draft.projects.filter((_,i)=>i!==index))}>Remove</button></div>)}
      <h2>8. Competition history</h2><p>Record your participation, achievements and outcomes.</p><div className="record-entry-grid"><input value={competitionDraft.title} onChange={e=>setCompetitionDraft(p=>({...p,title:e.target.value}))} placeholder="Competition name"/><input value={competitionDraft.organizer} onChange={e=>setCompetitionDraft(p=>({...p,organizer:e.target.value}))} placeholder="Organizer"/><input value={competitionDraft.result} onChange={e=>setCompetitionDraft(p=>({...p,result:e.target.value}))} placeholder="Result / round reached"/><input value={competitionDraft.year} onChange={e=>setCompetitionDraft(p=>({...p,year:e.target.value}))} placeholder="Year"/><button className="btn btn-outline-light" onClick={addCompetition}><Plus size={13}/> Add competition</button></div>{draft.competitionRecords.map((item,index)=><div className="record-item" key={`${item.title}-${index}`}><span><b>{item.title}</b><small>{item.organizer} · {item.result} · {item.year}</small></span><button onClick={()=>change('competitionRecords',draft.competitionRecords.filter((_,i)=>i!==index))}>Remove</button></div>)}
      <h2>9. Privacy</h2><label className="privacy-toggle"><input type="checkbox" checked={draft.publicProfile!==false} onChange={e=>change('publicProfile',e.target.checked)}/><span><b>Public student profile</b><small>When enabled, your public-facing portfolio can be viewed by other Hustlyspace users. Birthday and gender remain optional profile fields and are not part of fit scoring.</small></span></label>
      <button className="btn btn-coral profile-save-btn" onClick={()=>onSave(draft)}>Save profile <Check size={15}/></button>
    </section><aside className="profile-side panel"><div className="profile-preview-cover" style={draft.coverUrl?{backgroundImage:`linear-gradient(180deg,rgba(0,0,0,.05),rgba(0,0,0,.7)),url(${draft.coverUrl})`}:undefined}></div><span className="avatar-large profile-preview-avatar">{draft.avatarUrl?<img src={draft.avatarUrl} alt="Profile avatar"/>:(draft.name||'A').slice(0,1).toUpperCase()}</span><h3>{draft.name||'Your name'}</h3><p>{draft.tagline||draft.major||'Your profile headline'}</p>{draft.tribe&&<Pill tone="teal">{draft.tribe}</Pill>}<div className="profile-preview-meta">{draft.university&&<span><GraduationCap size={12}/>{draft.university}</span>}{draft.province&&<span><MapPin size={12}/>{draft.province}</span>}</div><div className="profile-tip"><Lightbulb size={16}/><span>Distinctive feature: link each skill to proof from a project, credential or competition. This builds a more trustworthy Skill Evidence Passport than a self-declared skill list alone.</span></div></aside></div></main>;
}

function TeamPoolPage({ competition, onBack }) {
  const teams=[{name:'Data Pioneers',looking:'Data Analysis, Presentation',members:3},{name:'North Star',looking:'Market Research, Finance',members:2},{name:'CaseCraft',looking:'Business Strategy, Research',members:3}];
  return <main className="page-shell existing-page"><button className="back-link" onClick={onBack}><ArrowLeft size={14}/> Back to competition</button><div className="page-heading"><div><div className="section-kicker">EXISTING HUSTLYSPACE WORKFLOW</div><h1>Competition Team Pool</h1><p>Explore teams connected with <b>{competition.title}</b>.</p></div></div><div className="team-pool-tabs"><Pill tone="teal">Teams</Pill><Pill>Rounds & Submit</Pill><Pill>Announcements</Pill><Pill>Discussion</Pill></div><div className="team-grid">{teams.map(t=><article className="team-card" key={t.name}><div className="team-avatar"><Users size={21}/></div><h3>{t.name}</h3><p>{t.members} members · Looking for</p><div className="tag-line">{t.looking.split(', ').map(s=><Pill key={s}>{s}</Pill>)}</div><button className="btn btn-outline-light">View team <ArrowRight size={13}/></button></article>)}</div><div className="data-footnote"><Info size={13}/> Team records are illustrative UI placeholders; this screen represents the existing Hustlyspace Team Pool destination.</div></main>;
}

function AppFooter({onNavigate}) { return <footer className="app-footer"><div><Brand onClick={()=>onNavigate('home')}/><span>Built to connect, build and grow.</span></div><div><b>Explore</b><button onClick={()=>onNavigate('home')}>Home</button><button onClick={()=>onNavigate('projects')}>Projects</button><button onClick={()=>onNavigate('activities')}>Your Activities</button></div><div><b>Your account</b><button onClick={()=>onNavigate('profile')}>Profile</button></div><small>Hustlyspace Enhanced · Student journey prototype · Demo data only.</small></footer>; }

export default App;
