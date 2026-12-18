"""
简历写作器 —— 基于匹配结果生成一页式简历内容

规则:
1. 仅使用直接匹配项+可强调关联项
2. 自我评价保留档案原有的技能等级和可追溯经历
3. 模块顺序按岗位优先级动态排列
4. 润色规则：专业化、结果导向、不新增事实
"""

from typing import Dict, List


class ResumeWriter:
    """简历内容生成模块"""

    def write(self, profile: Dict, matching_result: Dict) -> Dict:
        """生成简历各模块内容"""
        resume = {
            "personal_info": self._write_personal_info(profile),
            "job_intention": self._write_job_intention(profile, matching_result),
            "education": self._write_education(profile),
            "self_evaluation": self._write_self_evaluation(profile, matching_result),
            "skills": self._write_skills(profile),
            "experiences": self._write_experiences(profile, matching_result),
            "projects": self._write_projects(profile, matching_result),
            "certificates": self._write_certificates(profile),
            "portfolio": self._write_portfolio(profile),
            "module_order": self._determine_module_order(profile, matching_result),
        }

        return resume

    def _write_personal_info(self, profile: Dict) -> Dict:
        """写个人信息"""
        basic = profile.get("basic_info", {})
        return {
            "name": basic.get("name", ""),
            "phone": basic.get("phone", ""),
            "email": basic.get("email", ""),
            "city": basic.get("current_city", ""),
            "links": basic.get("links", {}),
        }

    def _write_job_intention(self, profile: Dict, matching_result: Dict) -> Dict:
        """写求职意向"""
        basic = profile.get("basic_info", {})
        return {
            "target": basic.get("target_direction", ""),
            "city": basic.get("target_city", ""),
            "status": basic.get("availability", ""),
        }

    def _write_education(self, profile: Dict) -> List[Dict]:
        """写教育经历"""
        edu_list = profile.get("education", [])
        result = []
        for edu in edu_list:
            result.append({
                "school": edu.get("school", ""),
                "major": edu.get("major", ""),
                "degree": edu.get("degree", ""),
                "period": edu.get("period", ""),
                "gpa": edu.get("gpa_rank", ""),
                "courses": edu.get("core_courses", ""),
                "thesis": edu.get("thesis_direction", ""),
            })
        return result

    def _write_self_evaluation(self, profile: Dict, matching_result: Dict) -> str:
        """只引用档案中的事实，把岗位要求和预计学习周期留在辅导报告。"""
        parts = []
        for job in profile.get("internships_jobs", []):
            if job.get("quantified_impact"):
                details = [job.get(k) for k in ("company", "role", "quantified_impact")]
                parts.append(" · ".join(str(x).strip() for x in details if x))
                break
        for level in ("精通", "熟练", "熟悉"):
            names = [s["name"] for s in profile.get("skills", [])
                     if s.get("level") == level and s.get("name")
                     and isinstance(s.get("evidence"), str) and s["evidence"].strip()]
            if names:
                parts.append(f"{level}：" + "、".join(names[:5]))
        return "。".join(part.rstrip("。") for part in parts)

    def _write_skills(self, profile: Dict) -> List[Dict]:
        """写技能清单"""
        skills = profile.get("skills", [])
        result = []

        # 按类别分组
        categorized = {}
        for s in skills:
            cat = s.get("category", "其他")
            if cat not in categorized:
                categorized[cat] = []
            categorized[cat].append(s)

        # 排序：熟悉的技能优先
        level_order = {"精通": 0, "熟练": 1, "熟悉": 2, "基础": 3, "了解": 4}
        for cat, skill_list in categorized.items():
            skill_list.sort(key=lambda s: level_order.get(s.get("level", "了解"), 5))

        return categorized

    def _write_experiences(self, profile: Dict, matching_result: Dict) -> List[Dict]:
        """写实习/工作经历（润色后）"""
        internships = profile.get("internships_jobs", [])
        result = []

        for job in internships:
            bullets = []

            # 职责 → 行动+结果
            responsibilities = job.get("responsibilities", "")
            if responsibilities:
                bullets.append(self._polish_bullet(responsibilities, job))

            # 量化成果
            if job.get("quantified_impact"):
                bullets.append(self._polish_bullet(job["quantified_impact"], job))

            # 问题-方案
            if job.get("problems_faced") and job.get("solutions"):
                bullets.append(self._polish_bullet(
                    f"问题：{job['problems_faced']}；方案：{job['solutions']}",
                    job
                ))

            # 限制 2-4 条
            bullets = bullets[:4]

            result.append({
                "company": job.get("company", ""),
                "role": job.get("role", ""),
                "period": job.get("period", ""),
                "bullets": bullets,
            })

        return result

    def _write_projects(self, profile: Dict, matching_result: Dict) -> List[Dict]:
        """写项目经历（润色后）"""
        projects = profile.get("projects", [])
        result = []

        for proj in projects:
            bullets = []

            # 我的角色+做了什么
            role = proj.get("my_role", "")
            if role:
                bullets.append(self._polish_bullet(role, proj))

            # 量化指标
            if proj.get("quantified_metrics"):
                bullets.append(self._polish_bullet(proj["quantified_metrics"], proj))

            # 亮点
            if proj.get("highlights"):
                bullets.append(self._polish_bullet(proj["highlights"], proj))

            bullets = bullets[:3]

            result.append({
                "name": proj.get("name", ""),
                "period": proj.get("period", ""),
                "bullets": bullets,
            })

        return result

    def _write_certificates(self, profile: Dict) -> List[Dict]:
        """写证书/荣誉"""
        return [
            {
                "name": c.get("name", ""),
                "issuer": c.get("issuer", ""),
                "date": c.get("date", ""),
                "level": c.get("level", ""),
            }
            for c in profile.get("certificates_honors", [])
        ]

    def _write_portfolio(self, profile: Dict) -> List[Dict]:
        """写作品链接"""
        return profile.get("portfolio", [])

    def _determine_module_order(self, profile: Dict, matching_result: Dict) -> List[str]:
        """按岗位优先级动态确定模块顺序"""
        # 默认顺序
        default_order = [
            "personal_info",
            "job_intention",
            "education",
            "self_evaluation",
            "experiences",
            "projects",
            "skills",
            "certificates",
            "portfolio",
        ]

        # 有实习经验的优先展示实习
        if profile.get("internships_jobs"):
            # 实习经历提前到自我评价之后
            return default_order

        # 有项目的优先展示项目
        if profile.get("projects") and len(profile.get("projects", [])) >= 2:
            # 项目经历提前
            reordered = default_order.copy()
            reordered.remove("projects")
            reordered.insert(reordered.index("education") + 1, "projects")
            return reordered

        return default_order

    def _polish_bullet(self, text: str, source: Dict) -> str:
        """不改变贡献角色，不补无来源的结果。"""
        return text.strip()
