function generateApp() {
  return {
    loading: false,
    error: null,
    downloadLinks: null,
    data: {
      personal_info: { full_name: "", email: "", phone: "", city: "", linkedin: "" },
      summary: "",
      experiences: [],
      educations: [],
      skills: [],
      languages: [],
      template: "classique",
      cv_language: "fr",
    },
    skillInput: "",

    addExperience() {
      this.data.experiences.push({
        title: "", company: "", start_date: "", end_date: "", location: "", bullets: [""],
      });
    },
    removeExperience(i) {
      this.data.experiences.splice(i, 1);
    },
    addBullet(exp) {
      exp.bullets.push("");
    },
    removeBullet(exp, i) {
      exp.bullets.splice(i, 1);
    },
    addEducation() {
      this.data.educations.push({ degree: "", school: "", start_date: "", end_date: "", location: "" });
    },
    removeEducation(i) {
      this.data.educations.splice(i, 1);
    },
    addSkill() {
      const s = this.skillInput.trim();
      if (s) {
        this.data.skills.push(s);
        this.skillInput = "";
      }
    },
    removeSkill(i) {
      this.data.skills.splice(i, 1);
    },
    addLanguage() {
      this.data.languages.push({ name: "", level: "" });
    },
    removeLanguage(i) {
      this.data.languages.splice(i, 1);
    },

    async submit() {
      this.loading = true;
      this.error = null;
      this.downloadLinks = null;
      try {
        const payload = JSON.parse(JSON.stringify(this.data));
        payload.experiences.forEach((exp) => {
          exp.bullets = exp.bullets.filter((b) => b.trim());
        });
        const res = await fetch("/api/generate", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(payload),
        });
        if (!res.ok) {
          const detail = await res.json().catch(() => ({}));
          throw new Error(detail.detail || "Erreur lors de la génération du CV.");
        }
        this.downloadLinks = await res.json();
      } catch (e) {
        this.error = e.message;
      } finally {
        this.loading = false;
      }
    },
  };
}
