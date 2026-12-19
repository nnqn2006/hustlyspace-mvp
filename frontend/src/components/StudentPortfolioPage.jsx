import React, { useCallback, useEffect, useMemo, useState } from "react";
import {
  AlertCircle, Award, BriefcaseBusiness, Check, CheckCircle2, ChevronDown,
  ExternalLink, GraduationCap, Info, Lightbulb, LoaderCircle, Plus,
  RefreshCw, Save, ShieldCheck, Trash2, UserRound, X, Pencil
} from "lucide-react";
import { studentPortfolioApi as api } from "../api/studentPortfolio";

const EMPTY_EXPERIENCE = {
  experience_type: "project", title: "", organization: "", role: "", description: "",
  start_date: "", end_date: "", is_current: false, outcome: "", evidence_url: "", skills_used: [], visibility: "private"
};
const EMPTY_ACHIEVEMENT = {
  achievement_type: "award", title: "", issuer: "", description: "", achieved_on: "", credential_url: "", visibility: "private"
};
const LEVELS = [
  { value: 1, label: "Beginner" }, { value: 2, label: "Basic" }, { value: 3, label: "Working proficiency" },
  { value: 4, label: "Advanced" }, { value: 5, label: "Expert" }
];
const safeDate = (value) => value ? String(value).slice(0, 10) : "";
const hourValue = (text) => {
  if (!text) return 6;
  if (text.includes("1–3")) return 2;
  if (text.includes("4–6")) return 5;
  if (text.includes("6–8")) return 7;
  if (text.includes("9–12")) return 10;
  if (text.includes("12+")) return 14;
  const number = Number.parseInt(text, 10);
  return Number.isFinite(number) ? number : 6;
};
const hoursLabel = (value) => {
  if (value <= 3) return "1–3 hours/week";
  if (value <= 6) return "4–6 hours/week";
  if (value <= 8) return "6–8 hours/week";
  if (value <= 12) return "9–12 hours/week";
  return "12+ hours/week";
};
const toChallenge = (value) => ({ "Beginner-friendly": "beginner", "Best fit": "intermediate", "Stretch challenge": "advanced", "Show me all levels": "open" }[value] || value || "open");
const fromChallenge = (value) => ({ beginner: "Beginner-friendly", intermediate: "Best fit", advanced: "Stretch challenge", open: "Show me all levels" }[value] || "Show me all levels");

function Field({ label, children, hint }) {
  return <label className="sp-field"><span>{label}</span>{children}{hint && <small>{hint}</small>}</label>;
}
function SectionHeading({ icon: Icon, title, description, count }) {
  return <div className="sp-section-heading"><div className="sp-section-icon"><Icon size={18}/></div><div className="sp-section-title"><h2>{title}</h2><p>{description}</p></div>{count !== undefined && <span className="sp-count">{count}</span>}</div>;
}

export default function StudentPortfolioPage({ legacyProfile, onProfileUpdated }) {
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");
  const [profile, setProfile] = useState(null);
  const [preferences, setPreferences] = useState({ primary_goal: "build_competition_portfolio", challenge_preference: "intermediate", available_hours_per_week: 6, preferred_team_size: 3, open_to_team_matching: true, preferred_competition_types: ["case_competition", "hackathon"] });
  const [interests, setInterests] = useState([]);
  const [skills, setSkills] = useState([]);
  const [catalog, setCatalog] = useState([]);
  const [categories, setCategories] = useState([]);
  const [experiences, setExperiences] = useState([]);
  const [achievements, setAchievements] = useState([]);
  const [basicDraft, setBasicDraft] = useState({});
  const [skillChoice, setSkillChoice] = useState("");
  const [evidenceDrafts, setEvidenceDrafts] = useState({});
  const [experienceDraft, setExperienceDraft] = useState(EMPTY_EXPERIENCE);
  const [achievementDraft, setAchievementDraft] = useState(EMPTY_ACHIEVEMENT);
  const [showExperienceForm, setShowExperienceForm] = useState(false);
  const [showAchievementForm, setShowAchievementForm] = useState(false);
  const [editingExperienceId, setEditingExperienceId] = useState(null);
  const [experienceEditDraft, setExperienceEditDraft] = useState(EMPTY_EXPERIENCE);
  const [editingAchievementId, setEditingAchievementId] = useState(null);
  const [achievementEditDraft, setAchievementEditDraft] = useState(EMPTY_ACHIEVEMENT);

  const load = useCallback(async () => {
    setLoading(true); setError("");
    try {
      let profileResult;
      try {
        profileResult = await api.getProfile();
      } catch (err) {
        if (err.status !== 404) throw err;
        profileResult = await api.createProfile({
          display_name: legacyProfile?.name || "Demo Student",
          university: legacyProfile?.university || null,
          major: legacyProfile?.major || null,
          profile_visibility: "private",
        });
      }
      const [prefResult, interestResult, skillResult, skillCatalog, categoryResult, experienceResult, achievementResult] = await Promise.all([
        api.getPreferences().catch(err => err.status === 404 ? null : Promise.reject(err)),
        api.getInterests(), api.getSkills(), api.getSkillCatalog(), api.getSkillCategories(),
        api.getExperiences(), api.getAchievements()
      ]);
      setProfile(profileResult);
      setBasicDraft({
        display_name: profileResult.display_name || "", tagline: profileResult.tagline || "", bio: profileResult.bio || "",
        university: profileResult.university || "", major: profileResult.major || "", study_year: profileResult.study_year || 1,
        graduation_year: profileResult.graduation_year || "", province: profileResult.province || "",
        linkedin_url: profileResult.linkedin_url || "", github_url: profileResult.github_url || "",
        portfolio_url: profileResult.portfolio_url || "", cv_url: profileResult.cv_url || "",
        profile_visibility: profileResult.profile_visibility || "private"
      });
      if (prefResult) setPreferences(prefResult);
      setInterests(interestResult || []);
      setSkills(skillResult || []);
      setCatalog(skillCatalog.items || []);
      setCategories(categoryResult || []);
      setExperiences(experienceResult || []);
      setAchievements(achievementResult || []);
    } catch (err) {
      setError(err.message || "Could not load your student portfolio.");
    } finally { setLoading(false); }
  }, [legacyProfile]);

  useEffect(() => { load(); }, [load]);
  const categoryById = useMemo(() => new Map(categories.map(item => [item.category_id, item])), [categories]);
  const usedSkillIds = useMemo(() => new Set(skills.map(item => item.skill_id)), [skills]);
  const profileCompleteness = useMemo(() => {
    const checks = [profile?.display_name, profile?.university, profile?.major, profile?.bio, skills.length, interests.length, experiences.length || achievements.length];
    return Math.round(checks.filter(Boolean).length / checks.length * 100);
  }, [profile, skills, interests, experiences, achievements]);

  const announce = (message) => { setNotice(message); setError(""); };
  const runAction = async (action, successMessage) => {
    setBusy(true); setError(""); setNotice("");
    try { await action(); await load(); if (successMessage) announce(successMessage); }
    catch (err) { setError(err.message || "Action failed."); }
    finally { setBusy(false); }
  };
  // Personal details, interests and preferences are collected into one page-level save action.
  // Skills, evidence, experiences and achievements keep their own explicit record-level actions.
  const saveAllProfileSettings = async () => runAction(async () => {
    const saved = await api.updateProfile({
      ...basicDraft,
      study_year: Number(basicDraft.study_year) || null,
      graduation_year: basicDraft.graduation_year ? Number(basicDraft.graduation_year) : null,
      tagline: basicDraft.tagline || null, bio: basicDraft.bio || null,
      university: basicDraft.university || null, major: basicDraft.major || null,
      province: basicDraft.province || null,
      linkedin_url: basicDraft.linkedin_url || null, github_url: basicDraft.github_url || null,
      portfolio_url: basicDraft.portfolio_url || null, cv_url: basicDraft.cv_url || null,
    });
    await api.saveInterests(interests.map(item => ({ domain_key: item.domain_key, priority: Number(item.priority) })));
    await api.savePreferences({
      primary_goal: preferences.primary_goal || null,
      challenge_preference: preferences.challenge_preference || "open",
      available_hours_per_week: Number(preferences.available_hours_per_week),
      preferred_team_size: preferences.preferred_team_size === "" ? null : Number(preferences.preferred_team_size),
      open_to_team_matching: Boolean(preferences.open_to_team_matching),
      preferred_competition_types: preferences.preferred_competition_types || [],
    });
    onProfileUpdated?.({ ...(legacyProfile || {}), name: saved.display_name, university: saved.university, major: saved.major, complete: true });
  }, "Profile details, interests and competition preferences saved successfully.");
  const addInterest = (key) => {
    if (!key || interests.some(item => item.domain_key === key)) return;
    if (interests.length >= 20) { setError("You can select up to 20 interests."); return; }
    setInterests(old => [...old, { domain_key: key, priority: 3 }]);
  };
  const changeInterest = (key, field, value) => setInterests(old => old.map(item => item.domain_key === key ? { ...item, [field]: value } : item));
  const removeInterest = (key) => setInterests(old => old.filter(item => item.domain_key !== key));
  const addSkill = async () => {
    const selected = catalog.find(item => item.skill_id === skillChoice);
    if (!selected) return;
    await runAction(() => api.addSkill({ skill_id: selected.skill_id, self_assessed_level: 3, is_highlighted: false }), `${selected.name_en} added to your profile.`);
    setSkillChoice("");
  };
  const updateSkill = async (skillId, patch) => runAction(() => api.updateSkill(skillId, patch), "Skill information updated.");
  const removeSkill = async (skillId) => {
    if (!window.confirm("Remove this skill? Its attached skill evidence will also be deleted.")) return;
    await runAction(() => api.deleteSkill(skillId), "Skill removed from your profile.");
  };
  const saveEvidence = async (skillId) => {
    const draft = evidenceDrafts[skillId] || {};
    if (!draft.title?.trim()) { setError("Enter an evidence title before saving."); return; }
    await runAction(() => api.addEvidence({
      skill_id: skillId, title: draft.title.trim(), evidence_type: draft.evidence_type || "project",
      description: draft.description || null, evidence_url: draft.evidence_url || null,
      issuer: draft.issuer || null, issued_on: draft.issued_on || null, visibility: "private"
    }), "Evidence submitted. It is pending review and does not count as verified yet.");
    setEvidenceDrafts(old => ({ ...old, [skillId]: {} }));
  };
  const addExperience = async (event) => {
    event.preventDefault();
    if (!experienceDraft.title.trim()) { setError("Experience title is required."); return; }
    await runAction(() => api.addExperience({
      ...experienceDraft, title: experienceDraft.title.trim(),
      start_date: experienceDraft.start_date || null, end_date: experienceDraft.is_current ? null : (experienceDraft.end_date || null),
      organization: experienceDraft.organization || null, role: experienceDraft.role || null,
      description: experienceDraft.description || null, outcome: experienceDraft.outcome || null,
      evidence_url: experienceDraft.evidence_url || null
    }), "Experience saved to your portfolio.");
    setExperienceDraft(EMPTY_EXPERIENCE); setShowExperienceForm(false);
  };
  const addAchievement = async (event) => {
    event.preventDefault();
    if (!achievementDraft.title.trim()) { setError("Achievement title is required."); return; }
    await runAction(() => api.addAchievement({
      ...achievementDraft, title: achievementDraft.title.trim(), issuer: achievementDraft.issuer || null,
      description: achievementDraft.description || null, achieved_on: achievementDraft.achieved_on || null,
      credential_url: achievementDraft.credential_url || null
    }), "Achievement saved to your portfolio.");
    setAchievementDraft(EMPTY_ACHIEVEMENT); setShowAchievementForm(false);
  };
  const startEditExperience = (item) => {
    setEditingExperienceId(item.experience_id);
    setExperienceEditDraft({ ...item, start_date: safeDate(item.start_date), end_date: safeDate(item.end_date), skills_used: item.skills_used || [] });
    setShowExperienceForm(false);
  };
  const saveExperienceEdit = async (event) => {
    event.preventDefault();
    await runAction(() => api.updateExperience(editingExperienceId, {
      ...experienceEditDraft, start_date: experienceEditDraft.start_date || null,
      end_date: experienceEditDraft.is_current ? null : (experienceEditDraft.end_date || null),
      organization: experienceEditDraft.organization || null, role: experienceEditDraft.role || null,
      description: experienceEditDraft.description || null, outcome: experienceEditDraft.outcome || null,
      evidence_url: experienceEditDraft.evidence_url || null,
    }), "Experience updated.");
    setEditingExperienceId(null); setExperienceEditDraft(EMPTY_EXPERIENCE);
  };
  const startEditAchievement = (item) => {
    setEditingAchievementId(item.achievement_id);
    setAchievementEditDraft({ ...item, achieved_on: safeDate(item.achieved_on) });
    setShowAchievementForm(false);
  };
  const saveAchievementEdit = async (event) => {
    event.preventDefault();
    await runAction(() => api.updateAchievement(editingAchievementId, {
      ...achievementEditDraft, issuer: achievementEditDraft.issuer || null,
      description: achievementEditDraft.description || null, achieved_on: achievementEditDraft.achieved_on || null,
      credential_url: achievementEditDraft.credential_url || null,
    }), "Achievement updated.");
    setEditingAchievementId(null); setAchievementEditDraft(EMPTY_ACHIEVEMENT);
  };
  const deleteExperience = async (id) => {
    if (!window.confirm("Delete this experience record?")) return;
    await runAction(() => api.deleteExperience(id), "Experience deleted.");
  };
  const deleteAchievement = async (id) => {
    if (!window.confirm("Delete this achievement?")) return;
    await runAction(() => api.deleteAchievement(id), "Achievement deleted.");
  };

  if (loading) return <main className="page-shell sp-page"><div className="sp-state"><LoaderCircle className="sp-spin"/> Loading your Student Portfolio from PostgreSQL…</div></main>;
  if (error && !profile) return <main className="page-shell sp-page"><div className="sp-state sp-error"><AlertCircle/><div><b>Could not load Student Portfolio</b><p>{error}</p><button className="btn btn-outline-light" onClick={load}><RefreshCw size={14}/> Retry</button></div></div></main>;

  return <main className="page-shell sp-page">
    <div className="page-heading sp-page-heading"><div><div className="section-kicker">STUDENT PORTFOLIO · DATABASE CONNECTED</div><h1>My student portfolio</h1><p>Your skills, experience and achievements are stored in your Hustlyspace account and used transparently by matching where stated.</p></div><div className="sp-heading-actions"><span className="sp-db-status"><i/> PostgreSQL synced</span><button className="btn btn-outline-light" onClick={load} disabled={busy}><RefreshCw size={14}/> Refresh</button></div></div>
    <div className="sp-completeness panel"><div><span>Portfolio completeness</span><b>{profileCompleteness}%</b></div><div className="sp-completeness-track"><i style={{width:`${profileCompleteness}%`}}/></div><small>Completeness is a profile-quality indicator; it is not part of the matching score.</small></div>
    {error && <div className="sp-alert sp-alert-error"><AlertCircle size={16}/>{error}<button onClick={()=>setError("")}><X size={14}/></button></div>}
    {notice && <div className="sp-alert sp-alert-success"><CheckCircle2 size={16}/>{notice}<button onClick={()=>setNotice("")}><X size={14}/></button></div>}

    <section className="panel sp-panel">
      <SectionHeading icon={UserRound} title="Personal & academic profile" description="These fields are stored in student_profiles and are not all used as matching signals."/>
      <div className="sp-form-grid">
        <Field label="Full name"><input value={basicDraft.display_name || ""} onChange={e=>setBasicDraft(p=>({...p,display_name:e.target.value}))}/></Field>
        <Field label="Tagline"><input value={basicDraft.tagline || ""} maxLength={180} onChange={e=>setBasicDraft(p=>({...p,tagline:e.target.value}))} placeholder="MIS student · Business analysis · Product"/></Field>
        <Field label="University"><input value={basicDraft.university || ""} onChange={e=>setBasicDraft(p=>({...p,university:e.target.value}))}/></Field>
        <Field label="Major"><input value={basicDraft.major || ""} onChange={e=>setBasicDraft(p=>({...p,major:e.target.value}))}/></Field>
        <Field label="Study year"><select value={basicDraft.study_year || 1} onChange={e=>setBasicDraft(p=>({...p,study_year:e.target.value}))}>{[1,2,3,4,5,6,7,8].map(v=><option key={v} value={v}>Year {v}</option>)}</select></Field>
        <Field label="Graduation year"><input type="number" min="2000" max="2100" value={basicDraft.graduation_year || ""} onChange={e=>setBasicDraft(p=>({...p,graduation_year:e.target.value}))}/></Field>
        <Field label="City / Province"><input value={basicDraft.province || ""} onChange={e=>setBasicDraft(p=>({...p,province:e.target.value}))}/></Field>
        <Field label="Profile visibility"><select value={basicDraft.profile_visibility || "private"} onChange={e=>setBasicDraft(p=>({...p,profile_visibility:e.target.value}))}><option value="private">Private</option><option value="public">Public</option></select></Field>
        <Field label="LinkedIn URL"><input value={basicDraft.linkedin_url || ""} onChange={e=>setBasicDraft(p=>({...p,linkedin_url:e.target.value}))} placeholder="https://…"/></Field>
        <Field label="GitHub URL"><input value={basicDraft.github_url || ""} onChange={e=>setBasicDraft(p=>({...p,github_url:e.target.value}))} placeholder="https://…"/></Field>
        <Field label="Portfolio URL"><input value={basicDraft.portfolio_url || ""} onChange={e=>setBasicDraft(p=>({...p,portfolio_url:e.target.value}))} placeholder="https://…"/></Field>
        <Field label="CV / Resume URL"><input value={basicDraft.cv_url || ""} onChange={e=>setBasicDraft(p=>({...p,cv_url:e.target.value}))} placeholder="https://…"/></Field>
        <Field label="About you"><textarea rows="4" value={basicDraft.bio || ""} onChange={e=>setBasicDraft(p=>({...p,bio:e.target.value}))} placeholder="Tell organizers and teammates about your goals and strengths."/></Field>
      </div>
    </section>

    <section className="panel sp-panel">
      <SectionHeading icon={GraduationCap} title="Skills & proficiency" description="These are the exact canonical skills read by Matching Engine. Up to five skills are supported in the current MVP." count={`${skills.length}/5`}/>
      <div className="sp-callout"><Info size={15}/><span>Matching currently uses each selected skill's <b>self-assessed level (1–5)</b> and approved competition skill mappings. Verified evidence is reported separately and affects confidence, not the current 45% skill score.</span></div>
      <div className="sp-add-row"><select value={skillChoice} onChange={e=>setSkillChoice(e.target.value)}><option value="">Choose a canonical skill…</option>{catalog.filter(item=>!usedSkillIds.has(item.skill_id)).map(item=><option key={item.skill_id} value={item.skill_id}>{item.name_en} · {item.category_id}</option>)}</select><button className="btn btn-outline-light" onClick={addSkill} disabled={!skillChoice || busy || skills.length>=5}><Plus size={14}/> Add skill</button></div>
      {skills.length === 0 ? <div className="sp-empty">No skills saved yet. Add a skill to start receiving skill-based recommendations.</div> : <div className="sp-skill-list">{skills.map(skill => <article className="sp-skill-card" key={skill.student_skill_id}>
        <div className="sp-skill-top"><div><b>{skill.name_en}</b><small>{skill.name_vi} · {skill.category_id}</small></div><span className="sp-skill-evidence-count">{skill.verified_evidence_count}/{skill.evidence_count} verified</span></div>
        <div className="sp-skill-controls"><Field label="Self-assessed level"><select value={skill.self_assessed_level} onChange={e=>updateSkill(skill.skill_id,{self_assessed_level:Number(e.target.value)})}>{LEVELS.map(level=><option key={level.value} value={level.value}>{level.value} · {level.label}</option>)}</select></Field><label className="sp-highlight"><input type="checkbox" checked={skill.is_highlighted} onChange={e=>updateSkill(skill.skill_id,{is_highlighted:e.target.checked})}/> Highlight on profile</label><button className="sp-delete" onClick={()=>removeSkill(skill.skill_id)} disabled={busy}><Trash2 size={14}/> Remove</button></div>
        <div className="sp-evidence-list">{(skill.evidence || []).map(item=><div className="sp-evidence-item" key={item.evidence_id}><span><b>{item.title}</b><small>{item.evidence_type.replaceAll("_", " ")} · {item.review_status.replaceAll("_", " ")}</small></span><span className={`sp-review-status ${item.review_status}`}>{item.review_status.replaceAll("_", " ")}</span><button aria-label="Remove evidence" onClick={()=>runAction(()=>api.deleteEvidence(item.evidence_id),"Evidence deleted.")}><X size={13}/></button></div>)}</div>
        <details className="sp-add-evidence"><summary><Plus size={14}/> Add evidence for {skill.name_en}</summary><div className="sp-form-grid"><Field label="Evidence title"><input value={evidenceDrafts[skill.skill_id]?.title || ""} onChange={e=>setEvidenceDrafts(old=>({...old,[skill.skill_id]:{...old[skill.skill_id],title:e.target.value}}))} placeholder="e.g. Market Research course project"/></Field><Field label="Evidence type"><select value={evidenceDrafts[skill.skill_id]?.evidence_type || "project"} onChange={e=>setEvidenceDrafts(old=>({...old,[skill.skill_id]:{...old[skill.skill_id],evidence_type:e.target.value}}))}>{["project","certificate","competition_result","portfolio","work_sample","course","other"].map(x=><option key={x} value={x}>{x.replaceAll("_"," ")}</option>)}</select></Field><Field label="Issuer / organization"><input value={evidenceDrafts[skill.skill_id]?.issuer || ""} onChange={e=>setEvidenceDrafts(old=>({...old,[skill.skill_id]:{...old[skill.skill_id],issuer:e.target.value}}))}/></Field><Field label="Proof URL"><input value={evidenceDrafts[skill.skill_id]?.evidence_url || ""} onChange={e=>setEvidenceDrafts(old=>({...old,[skill.skill_id]:{...old[skill.skill_id],evidence_url:e.target.value}}))} placeholder="https://…"/></Field><Field label="Description"><textarea rows="2" value={evidenceDrafts[skill.skill_id]?.description || ""} onChange={e=>setEvidenceDrafts(old=>({...old,[skill.skill_id]:{...old[skill.skill_id],description:e.target.value}}))}/></Field><Field label="Issued on"><input type="date" value={evidenceDrafts[skill.skill_id]?.issued_on || ""} onChange={e=>setEvidenceDrafts(old=>({...old,[skill.skill_id]:{...old[skill.skill_id],issued_on:e.target.value}}))}/></Field></div><button className="btn btn-outline-light" onClick={()=>saveEvidence(skill.skill_id)} disabled={busy}><Plus size={13}/> Submit evidence for review</button></details>
      </article>)}</div>}
    </section>

    <section className="panel sp-panel">
      <SectionHeading icon={BriefcaseBusiness} title="Experience & projects" description="Store projects, competitions, internships, work, research and leadership experience in PostgreSQL." count={experiences.length}/>
      <div className="sp-callout"><Lightbulb size={15}/><span>Important: Experience is currently portfolio context, not a direct scoring component in Matching Engine v1.0. Link canonical skills used in each experience so you can audit how your portfolio relates to your skills. We will only include it in scoring after a separately tested algorithm update.</span></div>
      <button className="btn btn-outline-light" onClick={()=>setShowExperienceForm(v=>!v)}><Plus size={14}/> Add experience</button>
      {showExperienceForm && <form className="sp-inline-form" onSubmit={addExperience}>
        <div className="sp-form-grid"><Field label="Type"><select value={experienceDraft.experience_type} onChange={e=>setExperienceDraft(p=>({...p,experience_type:e.target.value}))}>{["project","competition","internship","work","research","volunteering","leadership","other"].map(x=><option key={x}>{x}</option>)}</select></Field><Field label="Title *"><input required value={experienceDraft.title} onChange={e=>setExperienceDraft(p=>({...p,title:e.target.value}))} placeholder="e.g. Retail Analytics Dashboard"/></Field><Field label="Organization"><input value={experienceDraft.organization} onChange={e=>setExperienceDraft(p=>({...p,organization:e.target.value}))}/></Field><Field label="Your role"><input value={experienceDraft.role} onChange={e=>setExperienceDraft(p=>({...p,role:e.target.value}))}/></Field><Field label="Start date"><input type="date" value={experienceDraft.start_date} onChange={e=>setExperienceDraft(p=>({...p,start_date:e.target.value}))}/></Field><Field label="End date"><input type="date" disabled={experienceDraft.is_current} value={experienceDraft.end_date} onChange={e=>setExperienceDraft(p=>({...p,end_date:e.target.value}))}/></Field><Field label="Outcome / result"><input value={experienceDraft.outcome} onChange={e=>setExperienceDraft(p=>({...p,outcome:e.target.value}))} placeholder="e.g. Finalist, launched MVP, published paper"/></Field><Field label="Evidence URL"><input value={experienceDraft.evidence_url} onChange={e=>setExperienceDraft(p=>({...p,evidence_url:e.target.value}))} placeholder="https://…"/></Field><Field label="Description"><textarea rows="3" value={experienceDraft.description} onChange={e=>setExperienceDraft(p=>({...p,description:e.target.value}))}/></Field></div>
        <label className="sp-highlight"><input type="checkbox" checked={experienceDraft.is_current} onChange={e=>setExperienceDraft(p=>({...p,is_current:e.target.checked,end_date:""}))}/> Currently ongoing</label>
        <div className="sp-skills-used"><b>Skills used (from your saved skills)</b><div>{skills.map(skill=><label key={skill.skill_id}><input type="checkbox" checked={experienceDraft.skills_used.includes(skill.skill_id)} onChange={e=>setExperienceDraft(p=>({...p,skills_used:e.target.checked?[...p.skills_used,skill.skill_id]:p.skills_used.filter(x=>x!==skill.skill_id)}))}/>{skill.name_en}</label>)}</div></div>
        <div className="sp-form-actions"><button type="button" className="btn btn-outline-light" onClick={()=>setShowExperienceForm(false)}>Cancel</button><button type="submit" className="btn btn-coral" disabled={busy}><Save size={14}/> Save experience</button></div>
      </form>}
      {editingExperienceId && <form className="sp-inline-form" onSubmit={saveExperienceEdit}><div className="sp-record-edit-title">Edit experience</div><div className="sp-form-grid"><Field label="Type"><select value={experienceEditDraft.experience_type} onChange={e=>setExperienceEditDraft(p=>({...p,experience_type:e.target.value}))}>{["project","competition","internship","work","research","volunteering","leadership","other"].map(x=><option key={x}>{x}</option>)}</select></Field><Field label="Title *"><input required value={experienceEditDraft.title} onChange={e=>setExperienceEditDraft(p=>({...p,title:e.target.value}))}/></Field><Field label="Organization"><input value={experienceEditDraft.organization || ""} onChange={e=>setExperienceEditDraft(p=>({...p,organization:e.target.value}))}/></Field><Field label="Role"><input value={experienceEditDraft.role || ""} onChange={e=>setExperienceEditDraft(p=>({...p,role:e.target.value}))}/></Field><Field label="Start date"><input type="date" value={experienceEditDraft.start_date || ""} onChange={e=>setExperienceEditDraft(p=>({...p,start_date:e.target.value}))}/></Field><Field label="End date"><input type="date" disabled={experienceEditDraft.is_current} value={experienceEditDraft.end_date || ""} onChange={e=>setExperienceEditDraft(p=>({...p,end_date:e.target.value}))}/></Field><Field label="Outcome"><input value={experienceEditDraft.outcome || ""} onChange={e=>setExperienceEditDraft(p=>({...p,outcome:e.target.value}))}/></Field><Field label="Evidence URL"><input value={experienceEditDraft.evidence_url || ""} onChange={e=>setExperienceEditDraft(p=>({...p,evidence_url:e.target.value}))}/></Field><Field label="Description"><textarea rows="3" value={experienceEditDraft.description || ""} onChange={e=>setExperienceEditDraft(p=>({...p,description:e.target.value}))}/></Field></div><label className="sp-highlight"><input type="checkbox" checked={experienceEditDraft.is_current} onChange={e=>setExperienceEditDraft(p=>({...p,is_current:e.target.checked,end_date:""}))}/> Currently ongoing</label><div className="sp-skills-used"><b>Skills used</b><div>{skills.map(skill=><label key={skill.skill_id}><input type="checkbox" checked={(experienceEditDraft.skills_used || []).includes(skill.skill_id)} onChange={e=>setExperienceEditDraft(p=>({...p,skills_used:e.target.checked?[...(p.skills_used || []),skill.skill_id]:(p.skills_used || []).filter(x=>x!==skill.skill_id)}))}/>{skill.name_en}</label>)}</div></div><div className="sp-form-actions"><button type="button" className="btn btn-outline-light" onClick={()=>setEditingExperienceId(null)}>Cancel</button><button type="submit" className="btn btn-coral" disabled={busy}><Save size={14}/> Save changes</button></div></form>}
      <div className="sp-record-list">{experiences.length ? experiences.map(item=><article className="sp-record-card" key={item.experience_id}><div className="sp-record-header"><div><span className="sp-type-label">{item.experience_type.replaceAll("_"," ")}</span><h3>{item.title}</h3><p>{[item.role,item.organization].filter(Boolean).join(" · ")}</p></div><div className="sp-record-actions"><button className="sp-delete" onClick={()=>startEditExperience(item)}><Pencil size={13}/> Edit</button><button className="sp-delete" onClick={()=>deleteExperience(item.experience_id)}><Trash2 size={14}/> Delete</button></div></div>{item.description && <p className="sp-record-description">{item.description}</p>}<div className="sp-record-meta">{[safeDate(item.start_date), item.is_current ? "Present" : safeDate(item.end_date), item.outcome].filter(Boolean).join(" · ")}</div>{item.skills_used?.length>0 && <div className="sp-tags">{item.skills_used.map(id=><span key={id}>{catalog.find(s=>s.skill_id===id)?.name_en || id}</span>)}</div>}{item.evidence_url && <a href={item.evidence_url} target="_blank" rel="noreferrer">Open evidence <ExternalLink size={12}/></a>}</article>) : <div className="sp-empty">No experience records yet. Add a project, competition or research experience to build your portfolio.</div>}</div>
    </section>

    <section className="panel sp-panel">
      <SectionHeading icon={Award} title="Achievements & certificates" description="Record awards, certificates, publications, scholarships and recognition." count={achievements.length}/>
      <button className="btn btn-outline-light" onClick={()=>setShowAchievementForm(v=>!v)}><Plus size={14}/> Add achievement</button>
      {showAchievementForm && <form className="sp-inline-form" onSubmit={addAchievement}><div className="sp-form-grid"><Field label="Type"><select value={achievementDraft.achievement_type} onChange={e=>setAchievementDraft(p=>({...p,achievement_type:e.target.value}))}>{["award","certificate","publication","scholarship","recognition","other"].map(x=><option key={x}>{x}</option>)}</select></Field><Field label="Title *"><input required value={achievementDraft.title} onChange={e=>setAchievementDraft(p=>({...p,title:e.target.value}))} placeholder="e.g. Runner-up – AIS4EE"/></Field><Field label="Issuer"><input value={achievementDraft.issuer} onChange={e=>setAchievementDraft(p=>({...p,issuer:e.target.value}))}/></Field><Field label="Date"><input type="date" value={achievementDraft.achieved_on} onChange={e=>setAchievementDraft(p=>({...p,achieved_on:e.target.value}))}/></Field><Field label="Credential URL"><input value={achievementDraft.credential_url} onChange={e=>setAchievementDraft(p=>({...p,credential_url:e.target.value}))} placeholder="https://…"/></Field><Field label="Description"><textarea rows="3" value={achievementDraft.description} onChange={e=>setAchievementDraft(p=>({...p,description:e.target.value}))}/></Field></div><div className="sp-form-actions"><button type="button" className="btn btn-outline-light" onClick={()=>setShowAchievementForm(false)}>Cancel</button><button type="submit" className="btn btn-coral" disabled={busy}><Save size={14}/> Save achievement</button></div></form>}
      {editingAchievementId && <form className="sp-inline-form" onSubmit={saveAchievementEdit}><div className="sp-record-edit-title">Edit achievement</div><div className="sp-form-grid"><Field label="Type"><select value={achievementEditDraft.achievement_type} onChange={e=>setAchievementEditDraft(p=>({...p,achievement_type:e.target.value}))}>{["award","certificate","publication","scholarship","recognition","other"].map(x=><option key={x}>{x}</option>)}</select></Field><Field label="Title *"><input required value={achievementEditDraft.title} onChange={e=>setAchievementEditDraft(p=>({...p,title:e.target.value}))}/></Field><Field label="Issuer"><input value={achievementEditDraft.issuer || ""} onChange={e=>setAchievementEditDraft(p=>({...p,issuer:e.target.value}))}/></Field><Field label="Date"><input type="date" value={achievementEditDraft.achieved_on || ""} onChange={e=>setAchievementEditDraft(p=>({...p,achieved_on:e.target.value}))}/></Field><Field label="Credential URL"><input value={achievementEditDraft.credential_url || ""} onChange={e=>setAchievementEditDraft(p=>({...p,credential_url:e.target.value}))}/></Field><Field label="Description"><textarea rows="3" value={achievementEditDraft.description || ""} onChange={e=>setAchievementEditDraft(p=>({...p,description:e.target.value}))}/></Field></div><div className="sp-form-actions"><button type="button" className="btn btn-outline-light" onClick={()=>setEditingAchievementId(null)}>Cancel</button><button type="submit" className="btn btn-coral" disabled={busy}><Save size={14}/> Save changes</button></div></form>}
      <div className="sp-record-list">{achievements.length ? achievements.map(item=><article className="sp-record-card" key={item.achievement_id}><div className="sp-record-header"><div><span className="sp-type-label">{item.achievement_type}</span><h3>{item.title}</h3><p>{item.issuer || "Issuer not specified"}</p></div><div className="sp-record-actions"><button className="sp-delete" onClick={()=>startEditAchievement(item)}><Pencil size={13}/> Edit</button><button className="sp-delete" onClick={()=>deleteAchievement(item.achievement_id)}><Trash2 size={14}/> Delete</button></div></div>{item.description && <p className="sp-record-description">{item.description}</p>}<div className="sp-record-meta">{safeDate(item.achieved_on)}</div>{item.credential_url && <a href={item.credential_url} target="_blank" rel="noreferrer">Open credential <ExternalLink size={12}/></a>}</article>) : <div className="sp-empty">No achievements saved yet.</div>}</div>
    </section>

    <section className="panel sp-panel">
      <SectionHeading icon={CheckCircle2} title="Interests & competition preferences" description="These exact values contribute to Interest Alignment and Preference Fit."/>
      <div className="sp-interest-list">{interests.map(item=>{const category=categoryById.get(item.domain_key);return <div className="sp-interest-row" key={item.domain_key}><b>{category?.name_en || item.domain_key}</b><Field label="Priority"><select value={item.priority} onChange={e=>changeInterest(item.domain_key,"priority",Number(e.target.value))}>{[1,2,3,4,5].map(n=><option key={n} value={n}>{n}</option>)}</select></Field><button className="sp-delete" onClick={()=>removeInterest(item.domain_key)}><X size={14}/> Remove</button></div>})}</div>
      <div className="sp-add-row"><select value="" onChange={e=>addInterest(e.target.value)}><option value="">Add an interest category…</option>{categories.filter(item=>!interests.some(x=>x.domain_key===item.category_id)).map(item=><option key={item.category_id} value={item.category_id}>{item.name_en}</option>)}</select></div>
      <div className="sp-form-grid sp-preferences-grid"><Field label="Primary goal"><select value={preferences.primary_goal || "build_competition_portfolio"} onChange={e=>setPreferences(p=>({...p,primary_goal:e.target.value}))}><option value="build_competition_portfolio">Build competition portfolio</option><option value="gain_experience">Gain first competition experience</option><option value="win_awards">Win awards</option><option value="explore_career">Explore career interests</option><option value="network">Build network</option></select></Field><Field label="Challenge preference"><select value={fromChallenge(preferences.challenge_preference)} onChange={e=>setPreferences(p=>({...p,challenge_preference:toChallenge(e.target.value)}))}>{["Beginner-friendly","Best fit","Stretch challenge","Show me all levels"].map(x=><option key={x}>{x}</option>)}</select></Field><Field label="Available time"><select value={preferences.available_hours_per_week} onChange={e=>setPreferences(p=>({...p,available_hours_per_week:Number(e.target.value)}))}>{[2,5,7,10,14].map(v=><option key={v} value={v}>{hoursLabel(v)}</option>)}</select></Field><Field label="Preferred team size"><select value={preferences.preferred_team_size ?? ""} onChange={e=>setPreferences(p=>({...p,preferred_team_size:e.target.value}))}><option value="">No preference</option>{[1,2,3,4,5,6].map(v=><option key={v} value={v}>{v} members</option>)}</select></Field></div>
      <div className="sp-type-preferences"><b>Competition formats of interest</b><div>{[{key:"case_competition",label:"Case competition"},{key:"hackathon",label:"Hackathon"},{key:"research_competition",label:"Research / Paper"},{key:"startup_pitch",label:"Startup / Pitch"},{key:"finance_challenge",label:"Finance challenge"},{key:"marketing_challenge",label:"Marketing challenge"}].map(item=><label key={item.key}><input type="checkbox" checked={(preferences.preferred_competition_types || []).includes(item.key)} onChange={e=>setPreferences(p=>({...p,preferred_competition_types:e.target.checked?[...(p.preferred_competition_types||[]),item.key]:(p.preferred_competition_types||[]).filter(x=>x!==item.key)}))}/>{item.label}</label>)}</div></div>
      <label className="sp-checkbox-line"><input type="checkbox" checked={preferences.open_to_team_matching} onChange={e=>setPreferences(p=>({...p,open_to_team_matching:e.target.checked}))}/> Open to team matching</label>
    </section>

    <section className="panel sp-panel sp-transparency">
      <SectionHeading icon={ShieldCheck} title="What Matching Engine actually uses" description="Transparent view of the profile fields sent to the current matching algorithm."/>
      <div className="sp-transparency-grid"><div><b>Skill Alignment · 45%</b><p>Canonical skill IDs and your self-assessed level (1–5), matched against approved competition skill-tag mappings.</p><small>{skills.length} skills currently stored</small></div><div><b>Interest Alignment · 35%</b><p>Your saved category keys and priority (1–5), matched against approved domain-to-category mappings.</p><small>{interests.length} interest categories currently stored</small></div><div><b>Preference Fit · 20%</b><p>Preferred team size and challenge level, only where comparable competition data is available.</p><small>{preferences.preferred_team_size || "No team-size preference"} · {preferences.available_hours_per_week} hours/week stored</small></div><div className="sp-not-scored"><b>Experience & achievements · Context only</b><p>These records are saved in your portfolio, but do not directly change Matching v1.0 scores. Skill evidence is tracked separately; only reviewer-verified evidence increases evidence coverage and confidence.</p><small>{experiences.length} experiences · {achievements.length} achievements</small></div></div>
      <div className="sp-callout"><Info size={15}/><span>Match score indicates profile relevance only. It does not predict acceptance, progression or winning probability. Eligibility remains subject to current organizer rules.</span></div>
    </section>

    <section className="panel sp-panel sp-save-footer" aria-label="Save profile changes">
      <div className="sp-save-footer-copy">
        <b>Ready to save your profile?</b>
        <p>This saves personal and academic details, interests, and competition preferences. Skills, evidence, experiences and achievements are saved through their own actions.</p>
      </div>
      <button className="btn btn-coral" onClick={saveAllProfileSettings} disabled={busy}>
        {busy ? <LoaderCircle size={14} className="sp-spin"/> : <Save size={14}/>}
        {busy ? "Saving profile…" : "Save all profile changes"}
      </button>
    </section>
  </main>;
}
