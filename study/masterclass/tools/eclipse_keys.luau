-- Keys R6 clips in Eclipse Animator through its MCP bridge (paste into execute_luau, Edit mode, with a project open). Fills shared.E.
-- E.key(rig,part,{{frame,{v}},...})   torso/head v={turn,lean,tip,x,y,z}   limbs v={swing forward,out,twist,x,y,z}. One continuous curve through all keys
-- E.legs(rig,rightSteps,leftSteps,frames)   a step={from,to,x,z,heading[,drag=true]}: the foot stands still from..to, then walks (or is pushed) to the next
-- E.strip(rig,frames,columns,turn)   frozen coloured copies at x=400 for one screenshot: red = right arm, blue = left arm
-- then: E.call("animation.save_local") ; clear rig.AnimSaves ; E.call("export.bake_animation",{rig=rig}) ; save the place ; read it with tools/eclipse.py
local H=game:GetService("HttpService") local b=game:GetService("CoreGui").EclipseAnimatorMCP
local E={waits=0} shared.E=E
function E.call(n,a) for i=1,40 do local ok,r=pcall(function() return b:Invoke(n,a or {}) end) if ok and type(r)=="string" then r=H:JSONDecode(r) end if ok and r.ok then return r.result end local s=ok and H:JSONEncode(r) or tostring(r) if not s:find("Open an") then error(n..": "..s:sub(1,500)) end E.waits+=1 task.wait(.25) end error(n.." no project for 10 seconds") end
E.JOINT={Torso="RootJoint",Head="Neck",["Right Arm"]="Right Shoulder",["Left Arm"]="Left Shoulder",["Right Leg"]="Right Hip",["Left Leg"]="Left Hip"}
function E.tracks(rig) local t={} for _,x in E.call("animation.tracks",{}).tracks do if x.rig and x.rig.name==rig and x.joint then t[x.joint]=x.track end end return t end
-- Eclipse poses the rig by changing Motor6D.C0, so never read C0 from the rig: these are the R6 joints at rest
local N=CFrame.new local P6=N(0,0,0,-1,0,0,0,0,1,0,1,0) local RS,LS=N(0,0,0,0,0,1,0,1,0,-1,0,0),N(0,0,0,0,0,-1,0,1,0,1,0,0)
E.REST={Torso={P6,P6},Head={N(0,1,0)*P6,N(0,-.5,0)*P6},["Right Arm"]={N(1,.5,0)*RS,N(-.5,.5,0)*RS},["Left Arm"]={N(-1,.5,0)*LS,N(.5,.5,0)*LS},["Right Leg"]={N(1,-1,0)*RS,N(.5,1,0)*RS},["Left Leg"]={N(-1,-1,0)*LS,N(-.5,1,0)*LS}}
local function rad(v) return math.rad(v) end
-- a pose in readable joint turns -> the joint's own transform. torso/head: turn (+ = right shoulder ahead), lean forward, tip right. limbs: swing forward, out to the side, twist. then x y z = slid off the joint
function E.T(rig,part,v)
 local m={C0=E.REST[part][1],C1=E.REST[part][2]}
 local a,o,c=rad(v[1]),rad(v[2]),rad(v[3] or 0) local R
 if part=="Torso" or part=="Head" then R=CFrame.Angles(0,a,0)*CFrame.Angles(-o,0,0)*CFrame.Angles(0,0,-c) else local s=part:sub(1,1)=="R" and 1 or -1 R=CFrame.Angles(a,0,0)*CFrame.Angles(0,0,s*o)*CFrame.Angles(0,s*c,0) end
 local P=m.C0.Position+Vector3.new(v[4] or 0,v[5] or 0,v[6] or 0)
 return m.C0:Inverse()*(CFrame.new(P)*R*CFrame.new(-m.C1.Position))*m.C1
end
-- keys = {{frame, {numbers}}, ...}: speed runs on through every key, and only dies where the motion turns back
-- optional third item {s0, s1}: the segment from this key to the next leaves at s0 and arrives at s1 times its average speed (nil keeps the computed one),
-- e.g. {nil, 2} for a blow that must ARRIVE fast and stop dead at the next key (added 2026-12-06 for Thunder Fall's fist into the floor)
function E.key(rigName,part,keys)
 local rig=workspace[rigName] local tr=E.tracks(rigName)[E.JOINT[part]] local n=#keys local T,ax,D,h={}, {}, {}, {}
 for i,k in keys do T[i]=E.T(rig,part,k[2]) end
 for i=1,n-1 do local d=T[i]:Inverse()*T[i+1] local x,ang=d:ToAxisAngle() if ang>math.pi then ang=2*math.pi-ang x=-x end local mv=T[i+1].Position-T[i].Position ax[i]=T[i]:VectorToWorldSpace(x*ang)+mv*.6 D[i]=math.max(ax[i].Magnitude,1e-4) h[i]=keys[i+1][1]-keys[i][1] end
 local sp={} sp[1]=0 sp[n]=0
 for i=2,n-1 do local va,vb=D[i-1]/h[i-1],D[i]/h[i] local cos=ax[i-1].Unit:Dot(ax[i].Unit) if cos~=cos then cos=0 end local w=h[i]/(h[i-1]+h[i]) sp[i]=math.min(3*math.min(va,vb),va*w+vb*(1-w))*math.sqrt(math.max(0,cos)) end
 local out={} local last
 -- k[3]={leave,arrive}: speeds as multiples of the segment's average; leave "carry" leaves at the real speed the last segment arrived with
 for i,k in keys do local e
  if i<n then local s0,s1=sp[i]*h[i]/D[i],sp[i+1]*h[i]/D[i] if k[3] then s0=k[3][1] or s0 s1=k[3][2] or s1 end
   if s0=="carry" then s0=last and last*(D[i]/h[i])^-1 or sp[i]*h[i]/D[i] end last=s1*D[i]/h[i] e={style="Bezier",direction="InOut",bezier={1/3,math.clamp(s0/3,0,1),2/3,math.clamp(1-s1/3,0,1)}} else e={style="Sine",direction="InOut"} end
  table.insert(out,{track=tr,frame=k[1],space="RestDelta",value={kind="CFrame",components={T[i]:GetComponents()}},easing=e}) end
 return E.call("animation.set_keys",{keys=out})
end
local X,Y={-1.6,-1.0,-.6,0,.5,.9,1.4},{0,0,.2,.12,.39,.82,1.1}
function E.ahead(d) if d<=X[1] then return 0 end for i=1,#X-1 do if d<=X[i+1] then return Y[i]+(Y[i+1]-Y[i])*(d-X[i])/(X[i+1]-X[i]) end end return Y[#Y] end
local function yaw(rig) local z=rig.HumanoidRootPart.CFrame:VectorToObjectSpace(rig.Torso.CFrame.LookVector) return math.deg(math.atan2(-z.X,-z.Z)) end
local wrap=function(d) return (d+180)%360-180 end
local ease=function(u) u=math.clamp(u,0,1) return u*u*(3-2*u) end
function E.legs(rigName,R,L,frames)
 local rig=workspace[rigName] local root=rig.HumanoidRootPart
 for side,steps in {[1]=R,[-1]=L} do local part=side==1 and "Right Leg" or "Left Leg" local tr={rig={rigName},joint=E.JOINT[part]}
  E.call("rigging.setup_limb_points",{track=tr,pointA={0,1,0},pointB={0,-1,0},frame=0})
  local all={} for _,f in frames do all[f]=true end for i,s in steps do all[s[1]]=true if s[2]<frames[#frames] then all[s[2]]=true local n=steps[i+1] if n then all[math.floor((s[2]+n[1])/2)]=true end end end
  local fs={} for f in all do table.insert(fs,f) end table.sort(fs)
  for _,s in steps do E.call("animation.seek",{frame=s[1]}) task.wait() s.yaw=yaw(rig) end
  for _,f in fs do E.call("animation.seek",{frame=f}) task.wait() local now=yaw(rig)
   local k=1 for i,s in steps do if s[1]<=f then k=i end end local s=steps[k] local n=steps[k+1]
   local x,z,lift,knee=s[3],s[4],0,0 local h=s[5]+.45*wrap(now-s.yaw)
   if n and f>s[2] then local u=(f-s[2])/(n[1]-s[2]) local e=n.drag and (1-(1-u)^1.8) or ease(u) x=x+(n[3]-x)*e z=z+(n[4]-z)*e h=h+wrap(n[5]-h)*e if not n.drag then lift=math.sin(math.pi*u)*math.min(.7,.2+.2*math.sqrt((n[3]-s[3])^2+(n[4]-s[4])^2)) knee=math.sin(math.pi*u)*.4 end end
   local hip=root.CFrame:PointToObjectSpace((rig.Torso.CFrame*CFrame.new(side*.5,-1,0)).Position) local a=math.rad(h) local fwd=Vector3.new(-math.sin(a),0,-math.cos(a))
   local foot=Vector3.new(x,-3+lift,z) local d=(foot-hip*Vector3.new(1,0,1)):Dot(fwd) local top=root.CFrame*(hip+fwd*(math.max(E.ahead(d),d+.04)+knee))
   E.call("rigging.set_ik_control",{track=tr,control="root",frame=f,worldPosition={top.X,top.Y,top.Z}})
   E.call("rigging.set_ik_control",{track=tr,control="target",frame=f,worldCFrame={(root.CFrame*CFrame.new(foot)*CFrame.Angles(0,a,0)):GetComponents()}})
  end end
end
function E.strip(rigName,frames,cols,turn)
 local old=workspace:FindFirstChild("Strip") if old then old:Destroy() end local S=Instance.new("Folder") S.Name="Strip" S.Parent=workspace
 local rig=workspace[rigName] local root=rig.HumanoidRootPart.CFrame
 for i,f in frames do E.call("animation.seek",{frame=f}) task.wait()
  local m=Instance.new("Model") m.Name=tostring(f) local c,r=(i-1)%cols,math.floor((i-1)/cols)
  local base=CFrame.new(400+c*6.4,3-r*7.6,0)*CFrame.Angles(0,math.rad(turn or 0),0)
  for _,p in {"Torso","Head","Right Arm","Left Arm","Right Leg","Left Leg"} do local q=Instance.new("Part") q.Size=p=="Head" and Vector3.new(1.2,1.2,1.2) or rig[p].Size q.Anchored=true q.CanCollide=false q.TopSurface=0 q.BottomSurface=0 q.Material="SmoothPlastic"
   q.Color=({Torso=Color3.fromRGB(45,50,65),Head=Color3.fromRGB(240,205,160),["Right Arm"]=Color3.fromRGB(205,50,40),["Left Arm"]=Color3.fromRGB(50,110,225),["Right Leg"]=Color3.fromRGB(130,40,35),["Left Leg"]=Color3.fromRGB(35,70,150)})[p]
   local rel=root:ToObjectSpace(rig[p].CFrame) q.CFrame=base*rel q.Parent=m
   if p:find("Arm") or p:find("Leg") then local h=q:Clone() h.Size=Vector3.new(1.03,.4,1.03) h.Color=p:find("Arm") and Color3.fromRGB(245,215,170) or Color3.fromRGB(240,240,240) h.CFrame=q.CFrame*CFrame.new(0,-.82,0) h.Parent=m end
   if p=="Head" then local e=q:Clone() e.Size=Vector3.new(.7,.18,.1) e.Color=Color3.new(0,0,0) e.CFrame=q.CFrame*CFrame.new(0,.1,-.58) e.Parent=m end end
  local fl=Instance.new("Part") fl.Anchored=true fl.Size=Vector3.new(6,.1,4) fl.Color=Color3.fromRGB(120,140,120) fl.CFrame=CFrame.new(400+c*6.4,3-r*7.6-3.05,0) fl.Parent=m
  local g=Instance.new("BillboardGui") g.Size=UDim2.fromScale(2,1) g.StudsOffset=Vector3.new(0,3.6,0) g.AlwaysOnTop=true local t=Instance.new("TextLabel") t.Size=UDim2.fromScale(1,1) t.BackgroundTransparency=1 t.TextScaled=true t.TextColor3=Color3.new(1,1,0) t.TextStrokeTransparency=0 t.Text=tostring(f) t.Parent=g g.Adornee=fl g.StudsOffset=Vector3.new(0,6.4,0) g.Parent=fl
  m.Parent=S end
 local n=#frames local rows=math.ceil(n/cols) return (cols-1)*3.2+400, 3-(rows-1)*3.8
end
-- one leg, also in the air: {from,to,air={forward,up,back angle}}. The swinging foot travels with the body
function E.leg(rigName,side,steps,frames)
 local rig=workspace[rigName] local root=rig.HumanoidRootPart local part=side==1 and "Right Leg" or "Left Leg" local tr={rig={rigName},joint=E.JOINT[part]}
 E.call("rigging.setup_limb_points",{track=tr,pointA={0,1,0},pointB={0,-1,0},frame=0})
 local all={} for _,f in frames do all[f]=true end for i,s in steps do all[s[1]]=true if s[2]<frames[#frames] then all[s[2]]=true local n=steps[i+1] if n then all[math.floor((s[2]+n[1])/2)]=true end end end
 local fs={} for f in all do table.insert(fs,f) end table.sort(fs)
 local function hipAt() return root.CFrame:PointToObjectSpace((rig.Torso.CFrame*CFrame.new(side*.5,-1,0)).Position) end
 for _,s in steps do E.call("animation.seek",{frame=s[1]}) task.wait() s.yaw=yaw(rig) s.h0=hipAt() if s[2]<=frames[#frames] then E.call("animation.seek",{frame=s[2]}) task.wait() end s.h1=hipAt() end
 for _,f in fs do E.call("animation.seek",{frame=f}) task.wait() local now=yaw(rig) local hip=hipAt()
  local function fw(h) local a=rad(h) return Vector3.new(-math.sin(a),0,-math.cos(a)) end
  local function state(s,x,z,h,lift,knee)
   if s.air then local hh=s.air[4] or now local d=fw(hh) local top=hip+d*s.air[1]+Vector3.yAxis*s.air[2] local q=rad(s.air[3]) return top,top-Vector3.yAxis*2*math.cos(q)-d*2*math.sin(q),hh end
   local d=fw(h) local foot=Vector3.new(x,-3+lift,z) local q=(foot-hip*Vector3.new(1,0,1)):Dot(d) return hip+d*(math.max(E.ahead(q),q+.04)+knee),foot,h end
  local k=1 for i,s in steps do if s[1]<=f then k=i end end local s,n=steps[k],steps[k+1] local hs=s.air and now or s[5]+.45*wrap(now-s.yaw) local top,foot,h
  if n and f>s[2] then local u=(f-s[2])/(n[1]-s[2]) local e=n.drag and (1-(1-u)^1.8) or ease(u)
   if s.air or n.air then local t0,f0,a0=state(s,s[3],s[4],hs,0,0) local t1,f1,a1=state(n,n[3],n[4],n[5] or now,0,0) top=t0:Lerp(t1,e) foot=f0:Lerp(f1,e) foot=top+(foot-top).Unit*2 h=a0+wrap(a1-a0)*e
   elseif n.drag then top,foot,h=state(s,s[3]+(n[3]-s[3])*e,s[4]+(n[4]-s[4])*e,hs+wrap(n[5]-hs)*e,0,0)
   else local r0=Vector3.new(s[3]-s.h1.X,0,s[4]-s.h1.Z) local r1=Vector3.new(n[3]-n.h0.X,0,n[4]-n.h0.Z) local r=r0:Lerp(r1,e) local dist=(r1-r0).Magnitude
    top,foot,h=state(s,hip.X+r.X,hip.Z+r.Z,hs+wrap(n[5]-hs)*e,math.sin(math.pi*u)*math.min(1,.25+.35*dist),math.sin(math.pi*u)*.4) end
  else top,foot,h=state(s,s[3],s[4],hs,0,0) end
  local w0=root.CFrame*top E.call("rigging.set_ik_control",{track=tr,control="root",frame=f,worldPosition={w0.X,w0.Y,w0.Z}})
  E.call("rigging.set_ik_control",{track=tr,control="target",frame=f,worldCFrame={(root.CFrame*CFrame.new(foot)*CFrame.Angles(0,rad(h),0)):GetComponents()}})
 end return #fs end
-- the same strip with every pose moved to the middle, for someone who travels
function E.look(rigName,frames,cols,turn)
 E.strip(rigName,frames,cols,turn) local S=workspace.Strip
 for i,f in frames do local m=S[tostring(f)] local c,r=(i-1)%cols,math.floor((i-1)/cols) local x,y=400+c*6.4,3-r*7.6 local t for _,p in m:GetChildren() do if p.Size==Vector3.new(2,2,1) then t=p end end
  local d=Vector3.new(x-t.Position.X,0,0-t.Position.Z) for _,p in m:GetChildren() do if p.Size.X<5.9 then p.CFrame=p.CFrame+d end end end
end
return E
