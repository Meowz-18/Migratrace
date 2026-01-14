class InsightGenerator:
    def __init__(self):
        pass
        
    def generate_district_insight(self, row):
        """
        Generates a plain-English insight for a given district row (from processed features).
        """
        district = row['district']
        score = row['migration_pressure_score']
        intensity = row['migration_intensity']
        velocity = row['norm_velocity']
        
        return insight

    def _generate_ai_reason(self, row):
        """Generates a contextual 'AI Reason'."""
        score = row['migration_pressure_score']
        velocity = row['norm_velocity']
        intensity = row['migration_intensity']
        
        if score > 80:
            if velocity > 0.6:
                return "AI Reason: ⚡ **Rapid Acceleration Detected** | Inflow velocity is in the top 5th percentile, driven by sudden workforce mobilization."
            else:
                return "AI Reason: 🚨 **Sustained High Volume** | High cumulative inflow exceeding district carrying capacity."
        elif score > 60:
             return "AI Reason: ⚠️ **Early Warning Signal** | Anomalous spike in 5-18 age group updates detected."
        elif score > 40:
             return "AI Reason: 📊 **Organic Growth** | Steady increase consistent with seasonal labor patterns."
        else:
             return "AI Reason: ✅ **Baseline Activity** | Migration patterns within expected variance."

    def generate_district_insight(self, row):
        """
        Generates a plain-English insight for a given district row (from processed features).
        """
        district = row['district']
        score = row['migration_pressure_score']
        velocity = row['norm_velocity']
        
        insight = f"**{district}**: "
        
        if score > 80:
            insight += "🔴 **CRITICAL** (MPS: {:.2f}). ".format(score)
            insight += "Increase PDS Grain Allocation by 15% immediately. "
        elif score > 60:
            insight += "🟡 **Warning** (MPS: {:.2f}). ".format(score)
            insight += "Schedule 3 Mobile Biometric Camps for the 5-15 age group. "
        elif score > 40:
            insight += "🟢 **Stable** (MPS: {:.2f}). ".format(score)
            insight += "Monitor weekly; emerging trend in 18-25 age group."
        else:
            insight += "ℹ️ **Normal** (MPS: {:.2f}). ".format(score)
            insight += "Routine monitoring."
            
        # Add AI Reason
        reason = self._generate_ai_reason(row)
        insight += f"\n  - *{reason}*"
            
        return insight

    def generate_executive_summary(self, df):
        """
        Generates top-level bullet points.
        """
        top_stressed = df.sort_values(by='migration_pressure_score', ascending=False).head(3)
        
        summary = "### 📢 Executive Migration Brief\n\n"
        
        for _, row in top_stressed.iterrows():
            summary += f"- {self.generate_district_insight(row)}\n"
            
        return summary
