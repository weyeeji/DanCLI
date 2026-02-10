"""技能管理器"""

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Optional

from .models import Skill, SkillMetadata


class SkillManager:
    """技能管理器"""

    def __init__(self, skills_dir: Path | str):
        self.skills_dir = Path(skills_dir)
        self.skills_dir.mkdir(parents=True, exist_ok=True)
        self._cache: dict[str, Skill] = {}

    def list_skills(self) -> list[SkillMetadata]:
        """列出所有已学习的技能"""
        skills = []
        for meta_file in self.skills_dir.glob("*.meta.json"):
            try:
                with open(meta_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                skills.append(SkillMetadata(**data))
            except Exception:
                continue
        return sorted(skills, key=lambda s: s.learned_at, reverse=True)

    def get_skill(self, tool_name: str) -> Optional[Skill]:
        """获取指定技能"""
        # 检查缓存
        if tool_name in self._cache:
            return self._cache[tool_name]

        # 从文件加载
        md_path = self.skills_dir / f"{tool_name}.md"
        meta_path = self.skills_dir / f"{tool_name}.meta.json"

        if not md_path.exists() or not meta_path.exists():
            return None

        try:
            with open(meta_path, "r", encoding="utf-8") as f:
                meta_data = json.load(f)
            metadata = SkillMetadata(**meta_data)

            with open(md_path, "r", encoding="utf-8") as f:
                content = f.read()

            skill = Skill(
                metadata=metadata,
                markdown_content=content,
                file_path=md_path,
            )
            self._cache[tool_name] = skill
            return skill
        except Exception:
            return None

    def save_skill(self, skill: Skill) -> None:
        """保存技能"""
        md_path = self.skills_dir / f"{skill.metadata.tool_name}.md"
        meta_path = self.skills_dir / f"{skill.metadata.tool_name}.meta.json"

        # 保存 Markdown
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(skill.markdown_content)

        # 更新元数据
        skill.metadata.file_size = len(skill.markdown_content.encode("utf-8"))
        skill.metadata.updated_at = datetime.utcnow()

        # 保存元数据
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump(skill.metadata.dict(), f, indent=2, default=str)

        skill.file_path = md_path
        self._cache[skill.metadata.tool_name] = skill

    def delete_skill(self, tool_name: str) -> bool:
        """删除技能"""
        md_path = self.skills_dir / f"{tool_name}.md"
        meta_path = self.skills_dir / f"{tool_name}.meta.json"

        deleted = False
        if md_path.exists():
            md_path.unlink()
            deleted = True
        if meta_path.exists():
            meta_path.unlink()
            deleted = True

        if tool_name in self._cache:
            del self._cache[tool_name]

        return deleted

    def search_relevant(self, query: str, tool_name: str, max_chars: int = 4000) -> str:
        """搜索相关内容（简单实现）"""
        skill = self.get_skill(tool_name)
        if not skill:
            return ""

        content = skill.markdown_content

        # 提取查询关键词
        keywords = [w.lower() for w in query.split() if len(w) > 2]

        # 按章节分割
        sections = re.split(r"\n##+ ", content)

        # 计算每个章节的相关性分数
        scored_sections = []
        for section in sections:
            section_lower = section.lower()
            score = sum(1 for kw in keywords if kw in section_lower)
            if score > 0:
                scored_sections.append((score, section))

        # 按相关性排序
        scored_sections.sort(reverse=True, key=lambda x: x[0])

        # 组合结果
        result = []
        total_chars = 0
        for score, section in scored_sections:
            if total_chars + len(section) > max_chars:
                break
            result.append(section)
            total_chars += len(section)

        return "\n\n## ".join(result) if result else content[:max_chars]

    def skill_exists(self, tool_name: str) -> bool:
        """检查技能是否存在"""
        return (self.skills_dir / f"{tool_name}.md").exists()
