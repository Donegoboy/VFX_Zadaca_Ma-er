(event `self.ReceiveBeginPlay`
  (`self.EnableInput` self (`GameplayStatics.GetPlayerController` 0))
  (`KismetSystemLibrary.PrintString` "DZ1 demo: 1 = fire NS_BulletImpact | 2 = fire NS_BulletImpact_Heavy (bullets fly from MuzzleDark / MuzzleLight)" :`Duration` 600.0))

(event `Key|One`
  (:`Pressed` (`self.FireImpact` "/Game/VFX/DZ1/NS_BulletImpact.NS_BulletImpact")))

(event `Key|Two`
  (:`Pressed` (`self.FireImpact` "/Game/VFX/DZ1/NS_BulletImpact_Heavy.NS_BulletImpact_Heavy")))

(fn `FireImpact`
  (params (Effect :type "NiagaraSystem Object Reference"))
  (`|SpawnActorFromClass` :`Class` "/Game/VFX/DZ1/Projectile/BP_Bullet.BP_Bullet_C" :`SpawnTransform` (`SceneComponent.K2_GetComponentToWorld` :`self` (`self.MuzzleDark`)) :`CollisionHandlingOverride` "AlwaysSpawn" :`ImpactEffect` Effect)
  (`|SpawnActorFromClass` :`Class` "/Game/VFX/DZ1/Projectile/BP_Bullet.BP_Bullet_C" :`SpawnTransform` (`SceneComponent.K2_GetComponentToWorld` :`self` (`self.MuzzleLight`)) :`CollisionHandlingOverride` "AlwaysSpawn" :`ImpactEffect` Effect))
