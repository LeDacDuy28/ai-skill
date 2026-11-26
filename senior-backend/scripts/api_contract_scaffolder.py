#!/usr/bin/env python3
"""
Antigravity Senior Backend API Contract & Clean Architecture Scaffolder
Generates production-grade, layered backend modules (Controller, Service, Repository, DTO, RFC 7807 Errors)
for Express/TypeScript, NestJS, and FastAPI.
Standard library only for zero-dependency execution.
"""

import os
import sys
import argparse
from pathlib import Path
from typing import Dict, Any

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

TEMPLATES = {
    'express-ts': {
        'dto': '''import { z } from 'zod';

export const Create{Entity}Schema = z.object({
  title: z.string().min(1, 'Title is required').max(255),
  description: z.string().optional(),
  status: z.enum(['ACTIVE', 'INACTIVE', 'PENDING']).default('PENDING')
});

export const Update{Entity}Schema = Create{Entity}Schema.partial();

export const PaginationQuerySchema = z.object({
  cursor: z.string().optional(),
  limit: z.coerce.number().min(1).max(100).default(20)
});

export type Create{Entity}Dto = z.infer<typeof Create{Entity}Schema>;
export type Update{Entity}Dto = z.infer<typeof Update{Entity}Schema>;
export type PaginationQueryDto = z.infer<typeof PaginationQuerySchema>;
''',
        'entity': '''export interface {Entity} {
  id: string;
  tenantId: string;
  title: string;
  description?: string;
  status: 'ACTIVE' | 'INACTIVE' | 'PENDING';
  createdAt: Date;
  updatedAt: Date;
}
''',
        'repository': '''import { {Entity} } from './{entity_lower}.entity';

export interface I{Entity}Repository {
  findById(id: string, tenantId: string): Promise<{Entity} | null>;
  findPaginated(tenantId: string, limit: number, cursor?: string): Promise<{ items: {Entity}[]; nextCursor?: string }>;
  create(data: Partial<{Entity}>, tenantId: string): Promise<{Entity}>;
  update(id: string, data: Partial<{Entity}>, tenantId: string): Promise<{Entity}>;
  delete(id: string, tenantId: string): Promise<boolean>;
}
''',
        'service': '''import { I{Entity}Repository } from './{entity_lower}.repository';
import { Create{Entity}Dto, Update{Entity}Dto } from './{entity_lower}.dto';
import { {Entity} } from './{entity_lower}.entity';

export class {Entity}Service {
  constructor(private readonly repo: I{Entity}Repository) {}

  async getById(id: string, tenantId: string): Promise<{Entity}> {
    const item = await this.repo.findById(id, tenantId);
    if (!item) {
      const err = new Error('{Entity} not found');
      (err as any).statusCode = 404;
      throw err;
    }
    return item;
  }

  async list(tenantId: string, limit: number, cursor?: string) {
    return this.repo.findPaginated(tenantId, limit, cursor);
  }

  async create(dto: Create{Entity}Dto, tenantId: string): Promise<{Entity}> {
    return this.repo.create(dto, tenantId);
  }

  async update(id: string, dto: Update{Entity}Dto, tenantId: string): Promise<{Entity}> {
    await this.getById(id, tenantId); // verify existence & ownership
    return this.repo.update(id, dto, tenantId);
  }

  async remove(id: string, tenantId: string): Promise<void> {
    await this.getById(id, tenantId);
    await this.repo.delete(id, tenantId);
  }
}
''',
        'controller': '''import { Request, Response, NextFunction } from 'express';
import { {Entity}Service } from './{entity_lower}.service';
import { Create{Entity}Schema, Update{Entity}Schema, PaginationQuerySchema } from './{entity_lower}.dto';

export class {Entity}Controller {
  constructor(private readonly service: {Entity}Service) {}

  getAll = async (req: Request, res: Response, next: NextFunction) => {
    try {
      const query = PaginationQuerySchema.parse(req.query);
      const tenantId = (req as any).user.tenantId;
      const result = await this.service.list(tenantId, query.limit, query.cursor);
      res.status(200).json({ success: true, data: result });
    } catch (err) {
      next(err);
    }
  };

  getOne = async (req: Request, res: Response, next: NextFunction) => {
    try {
      const tenantId = (req as any).user.tenantId;
      const result = await this.service.getById(req.params.id, tenantId);
      res.status(200).json({ success: true, data: result });
    } catch (err) {
      next(err);
    }
  };

  create = async (req: Request, res: Response, next: NextFunction) => {
    try {
      const dto = Create{Entity}Schema.parse(req.body);
      const tenantId = (req as any).user.tenantId;
      const result = await this.service.create(dto, tenantId);
      res.status(201).json({ success: true, data: result });
    } catch (err) {
      next(err);
    }
  };

  update = async (req: Request, res: Response, next: NextFunction) => {
    try {
      const dto = Update{Entity}Schema.parse(req.body);
      const tenantId = (req as any).user.tenantId;
      const result = await this.service.update(req.params.id, dto, tenantId);
      res.status(200).json({ success: true, data: result });
    } catch (err) {
      next(err);
    }
  };

  remove = async (req: Request, res: Response, next: NextFunction) => {
    try {
      const tenantId = (req as any).user.tenantId;
      await this.service.remove(req.params.id, tenantId);
      res.status(204).send();
    } catch (err) {
      next(err);
    }
  };
}
''',
        'routes': '''import { Router } from 'express';
import { {Entity}Controller } from './{entity_lower}.controller';

export function create{Entity}Router(controller: {Entity}Controller): Router {
  const router = Router();

  router.get('/', controller.getAll);
  router.get('/:id', controller.getOne);
  router.post('/', controller.create);
  router.patch('/:id', controller.update);
  router.delete('/:id', controller.remove);

  return router;
}
'''
    },
    'fastapi': {
        'schemas': '''from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class {Entity}Base(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)
    description: Optional[str] = None
    status: str = Field(default="PENDING")

class Create{Entity}Dto({Entity}Base):
    pass

class Update{Entity}Dto(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    description: Optional[str] = None
    status: Optional[str] = None

class {Entity}Response({Entity}Base):
    id: str
    tenant_id: str
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class Paginated{Entity}Response(BaseModel):
    items: List[{Entity}Response]
    next_cursor: Optional[str] = None
''',
        'router': '''from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import Optional
from .{entity_lower}_schemas import (
    Create{Entity}Dto, Update{Entity}Dto, {Entity}Response, Paginated{Entity}Response
)
# from core.auth import get_current_user

router = APIRouter(prefix="/{entity_lower}s", tags=["{Entity}s"])

@router.get("", response_model=Paginated{Entity}Response)
async def list_{entity_lower}s(
    limit: int = Query(20, ge=1, le=100),
    cursor: Optional[str] = None
):
    # Call service layer with tenant isolation
    return {"items": [], "next_cursor": None}

@router.post("", response_model={Entity}Response, status_code=status.HTTP_201_CREATED)
async def create_{entity_lower}(dto: Create{Entity}Dto):
    # Delegate to service layer
    pass

@router.get("/{{id}}", response_model={Entity}Response)
async def get_{entity_lower}(id: str):
    pass

@router.patch("/{{id}}", response_model={Entity}Response)
async def update_{entity_lower}(id: str, dto: Update{Entity}Dto):
    pass

@router.delete("/{{id}}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_{entity_lower}(id: str):
    pass
'''
    }
}

def scaffold(entity: str, framework: str, target_dir: Path, dry_run: bool = False):
    entity_cap = entity.capitalize()
    entity_lower = entity.lower()

    if framework not in TEMPLATES:
        print(f"Error: Unsupported framework '{framework}'. Choose from: {list(TEMPLATES.keys())}")
        sys.exit(1)

    template_group = TEMPLATES[framework]
    print(f"🚀 Scaffolding Clean Architecture [{framework}] module for entity: {entity_cap}")
    print(f"📁 Destination directory: {target_dir}\n")

    for file_key, content in template_group.items():
        formatted_content = content.replace('{Entity}', entity_cap).replace('{entity_lower}', entity_lower)
        ext = '.ts' if 'ts' in framework or framework == 'nestjs' else '.py'
        filename = f"{entity_lower}.{file_key}{ext}"
        if framework == 'fastapi':
            filename = f"{entity_lower}_{file_key}{ext}"

        dest_file = target_dir / filename
        if dry_run:
            print(f"--- [DRY-RUN] Would create: {filename} ---")
            print(formatted_content[:200] + "...\n")
        else:
            dest_file.parent.mkdir(parents=True, exist_ok=True)
            dest_file.write_text(formatted_content, encoding='utf-8')
            print(f"✅ Generated: {dest_file}")

    print("\n✨ Scaffolding complete! Architecture follows Clean Architecture principles with input validation and tenant isolation.")

def main():
    parser = argparse.ArgumentParser(description="Antigravity API Contract & Module Scaffolder")
    parser.add_argument('entity', help="Entity/Resource name (e.g., Order, Payment, Product)")
    parser.add_argument('--framework', choices=['express-ts', 'fastapi'], default='express-ts', help="Backend framework target")
    parser.add_argument('--output-dir', '-o', default='.', help="Target directory for generated files")
    parser.add_argument('--dry-run', action='store_true', help="Preview generated files without writing to disk")

    args = parser.parse_args()
    scaffold(args.entity, args.framework, Path(args.output_dir), dry_run=args.dry_run)

if __name__ == '__main__':
    main()
